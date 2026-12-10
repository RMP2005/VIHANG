"""Collect South Asian Sarus Crane candidates from selected Wikimedia Commons metadata."""

import argparse
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.parse import urlsplit

from PIL import Image, ImageOps

from collect_pilot import ACADEMIC_TAXA, HASH_DISTANCE, difference_hash
from inspect_pilot import MAX_PHOTO_BYTES, read_public_url
from train_pilot import write_json

TAXON = 508056


class Credit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []
        self.links = []
        self.inside_link = False

    def handle_starttag(self, tag, attributes):
        if tag == "a":
            self.inside_link = True

    def handle_endtag(self, tag):
        if tag == "a":
            self.inside_link = False

    def handle_data(self, value):
        if value.strip():
            self.text.append(value.strip())
            if self.inside_link:
                self.links.append(value.strip())


def photo_info(page):
    if not page.get("imageinfo"):
        return None
    info = page["imageinfo"][0]
    metadata = info["extmetadata"]
    license_name = metadata.get("LicenseShortName", {}).get("value", "")
    license_url = metadata.get("LicenseUrl", {}).get("value", "")
    if license_name not in {"CC0", "CC BY 2.0", "CC BY 3.0", "CC BY 4.0"} or not license_url:
        return None
    artist = Credit()
    artist.feed(metadata.get("Artist", {}).get("value", ""))
    credit = " ".join(artist.text)
    author_key = " ".join(artist.links or artist.text).casefold()
    url = urlsplit(info.get("thumburl", ""))
    if (not credit or not author_key or url.scheme != "https"
        or url.hostname not in {"thumb.wikimedia.org", "upload.wikimedia.org"}):
        return None
    return credit, author_key, license_name, license_url, url._replace(query="", fragment="").geturl()


def preview(url):
    raw = read_public_url(url, MAX_PHOTO_BYTES)
    with Image.open(BytesIO(raw)) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
    image.thumbnail((240, 240), Image.Resampling.LANCZOS)
    if min(image.size) < 96:
        raise ValueError("Preview is too small")
    data = BytesIO()
    image.save(data, format="JPEG", quality=93)
    with Image.open(data) as encoded:
        fingerprint = difference_hash(encoded)
    return data.getvalue(), list(image.size), fingerprint


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--metadata", action="append", type=Path, required=True)
    parser.add_argument("--exclude-manifest", action="append", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output directory")
    prior = [row for path in args.exclude_manifest for row in json.loads(path.read_text())["photos"]]
    digests = {row["sha256"] for row in prior}
    fingerprints = {int(row["dhash"], 16) for row in prior}
    authors = {row["author_key"] for row in prior}
    pages = {int(key): page for path in args.metadata
             for key, page in json.loads(path.read_text()).get("query", {}).get("pages", {}).items()}
    common_name, scientific_name = ACADEMIC_TAXA[TAXON]
    counts, rejected = Counter(), Counter()
    rows = []
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as temporary:
        target = Path(temporary) / "commons"
        target.mkdir()
        for page_id, page in sorted(pages.items()):
            metadata = photo_info(page)
            if metadata is None:
                rejected["license_credit_or_thumbnail"] += 1
                continue
            credit, author, license_name, license_url, url = metadata
            if author in authors or counts[author] >= 2:
                rejected["contributor_protection_or_cap"] += 1
                continue
            try:
                data, dimensions, fingerprint = preview(url)
            except (OSError, URLError, ValueError):
                rejected["unavailable_or_unreadable"] += 1
                continue
            digest = sha256(data).hexdigest()
            if digest in digests or any((fingerprint ^ earlier).bit_count() <= HASH_DISTANCE for earlier in fingerprints):
                rejected["duplicate_preview"] += 1
                continue
            filename = f"commons-{page_id}.jpg"
            (target / filename).write_bytes(data)
            # Commons page IDs occupy a separate namespace from iNaturalist IDs.
            file_page = page["imageinfo"][0]["descriptionurl"]
            rows.append({
                "source": "Wikimedia Commons", "taxon_id": TAXON, "common_name": common_name,
                "scientific_name": scientific_name, "observation_id": -page_id, "photo_id": -page_id,
                "observation_url": file_page, "photo_url": file_page, "download_url": url,
                "observer_id": f"commons:{author}", "author_key": author, "file": filename,
                "license_code": "cc0" if license_name == "CC0" else "cc-by",
                "license_name": license_name, "license_url": license_url, "attribution": credit,
                "dimensions": dimensions, "sha256": digest, "dhash": f"{fingerprint:016x}",
            })
            counts[author] += 1
            digests.add(digest)
            fingerprints.add(fingerprint)
        if not rows:
            parser.error(f"No eligible Commons previews: {dict(rejected)}")
        write_json(target / "manifest.json", {
            "source": "Wikimedia Commons South Asian Sarus Crane files",
            "metadata_sha256": {path.name: sha256(path.read_bytes()).hexdigest() for path in args.metadata},
            "rejected": dict(rejected), "photos": rows,
        })
        target.rename(args.output)
    print(f"{len(rows)} candidates, {len(counts)} photographers, {dict(rejected)}")


if __name__ == "__main__":
    main()
