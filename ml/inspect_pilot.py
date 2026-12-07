"""Collect a bounded, photo-license-checked sample for visual QA."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen

from PIL import Image

KARNATAKA = 7043
PILOT_TAXA = {
    1204: "Pavo cristatus",
    2599: "Alcedo atthis",
    2229: "Merops orientalis",
}
PHOTO_LICENSES = {"cc0", "cc-by"}
MAX_METADATA_BYTES = 8 * 1024 * 1024
MAX_PHOTO_BYTES = 2 * 1024 * 1024


def read_public_url(url, max_bytes):
    request = Request(url, headers={"User-Agent": "VIHANG academic dataset QA"})
    with urlopen(request, timeout=20) as response:
        data = response.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError(f"Response exceeds sample byte limit at {urlsplit(url).hostname}")
    return data


def photo_preview(photo, size="medium"):
    url = urlsplit(photo["url"] or "")
    if url.scheme != "https" or url.hostname != "inaturalist-open-data.s3.amazonaws.com":
        return None
    path = Path(url.path)
    if path.parent.name != str(photo["id"]):
        return None
    if path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
        return None
    return urlunsplit(url._replace(path=str(path.with_stem(size)), query="", fragment=""))


def collect_sample(directory, place_id, samples_per_taxon):
    seen_observers = set()
    seen_hashes = set()
    records = []
    for taxon_id, scientific_name in PILOT_TAXA.items():
        params = urlencode({
            "taxon_id": taxon_id, "place_id": place_id, "quality_grade": "research",
            "photo_license": "CC0,CC-BY", "photos": "true", "per_page": 30,
            "order_by": "id", "order": "desc",
        })
        observations = json.loads(read_public_url(
            f"https://api.inaturalist.org/v1/observations?{params}", MAX_METADATA_BYTES
        ))["results"]
        sampled = 0
        for observation in observations:
            observer_id = observation["user"]["id"]
            if observer_id in seen_observers or observation["taxon"]["id"] != taxon_id:
                continue
            for photo in observation["photos"]:
                license_code = photo.get("license_code")
                attribution = photo.get("attribution")
                if license_code not in PHOTO_LICENSES or not attribution:
                    continue
                preview = photo_preview(photo)
                if not preview:
                    continue
                data = read_public_url(preview, MAX_PHOTO_BYTES)
                digest = sha256(data).hexdigest()
                if digest in seen_hashes:
                    continue
                with Image.open(BytesIO(data)) as image:
                    image.load()
                    dimensions = list(image.size)
                filename = f"{photo['id']}{Path(urlsplit(preview).path).suffix.lower()}"
                (directory / filename).write_bytes(data)
                records.append({
                    "taxon_id": taxon_id,
                    "scientific_name": scientific_name,
                    "observation_id": observation["id"],
                    "observation_url": observation["uri"],
                    "observed_on": observation["observed_on"],
                    "observer_id": observer_id,
                    "photo_id": photo["id"],
                    "photo_url": f"https://www.inaturalist.org/photos/{photo['id']}",
                    "license_code": license_code,
                    "attribution": attribution,
                    "download_url": preview,
                    "file": filename,
                    "sha256": digest,
                    "dimensions": dimensions,
                })
                seen_observers.add(observer_id)
                seen_hashes.add(digest)
                sampled += 1
                break
            if sampled == samples_per_taxon:
                break
        if sampled != samples_per_taxon:
            raise RuntimeError(f"Only {sampled} eligible sample photos found for {scientific_name}")
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for images and their manifest")
    parser.add_argument("--place-id", type=int, default=KARNATAKA)
    parser.add_argument("--samples-per-taxon", type=int, choices=range(1, 9), default=4)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output directory")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as temporary:
        sample = Path(temporary) / "sample"
        sample.mkdir()
        records = collect_sample(sample, args.place_id, args.samples_per_taxon)
        manifest = {
            "source": "iNaturalist",
            "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
            "place_id": args.place_id,
            "purpose": "Visual QA sample",
            "photos": records,
        }
        (sample / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        sample.rename(args.output)
    for name, count in Counter(record["scientific_name"] for record in records).items():
        print(f"{name}: {count} photos")


if __name__ == "__main__":
    main()
