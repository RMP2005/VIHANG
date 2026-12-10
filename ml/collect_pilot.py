"""Collect a small, licensed India photo pilot with capped photographer contributions."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from functools import partial
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep
from urllib.error import URLError
from urllib.parse import urlencode, urlsplit

from PIL import Image, ImageOps

from inspect_pilot import MAX_PHOTO_BYTES, PHOTO_LICENSES, photo_preview, read_public_url

INDIA = 6681
TAXA = {
    1204: ("Indian Peafowl", "Pavo cristatus"),
    2599: ("Common Kingfisher", "Alcedo atthis"),
    2229: ("Asian Green Bee-eater", "Merops orientalis"),
    204519: ("White-throated Kingfisher", "Halcyon smyrnensis"),
    979665: ("Indian Roller", "Coracias benghalensis"),
    204454: ("Common Myna", "Acridotheres tristis"),
}
EXTRA_TAXA = {
    8031: ("House Crow", "Corvus splendens"),
    15347: ("Common Tailorbird", "Orthotomus sutorius"),
    4871: ("Red-wattled Lapwing", "Vanellus indicus"),
    8305: ("Rufous Treepie", "Dendrocitta vagabunda"),
}
ACADEMIC_TAXA = TAXA | EXTRA_TAXA | {
    367535: ("Brown-headed Barbet", "Psilopogon zeylanicus"),
    1585373: ("Eastern Cattle-Egret", "Ardea coromanda"),
    9639: ("Common Rosefinch", "Carpodacus erythrinus"),
    367521: ("Coppersmith Barbet", "Psilopogon haemacephalus"),
    14146: ("Forest Wagtail", "Dendronanthus indicus"),
    13688: ("Gray Wagtail", "Motacilla cinerea"),
    20969: ("Hoopoe", "Upupa epops"),
    5540: ("Indian Grey Hornbill", "Ocyceros birostris"),
    14388: ("Indian Pitta", "Pitta brachyura"),
    1289423: ("Jungle Babbler", "Argya striata"),
    4857: ("Northern Lapwing", "Vanellus vanellus"),
    7068: ("Ruddy Shelduck", "Tadorna ferruginea"),
    508056: ("Sarus Crane", "Antigone antigone"),
    199: ("White-breasted Waterhen", "Amaurornis phoenicurus"),
    13695: ("White Wagtail", "Motacilla alba"),
}
COLLECTION_TAXA = ACADEMIC_TAXA | {
    8026: ("Large-billed Crow", "Corvus macrorhynchos"),
    3017: ("Rock Pigeon", "Columba livia"),
    13858: ("House Sparrow", "Passer domesticus"),
    5268: ("Black Kite", "Milvus migrans"),
    18911: ("Rose-ringed Parakeet", "Psittacula krameri"),
}
MAX_PAGES = 6
MAX_METADATA_BYTES = 2 * 1024 * 1024
HASH_DISTANCE = 3
MAX_PER_SPECIES_CONTRIBUTOR = 2
IDENTITY_KEYS = ("photo_id", "observation_id", "observer_id", "author_key")


def load_observations(taxon_id, before_id, place_id, include_descendants=False):
    filters = {
        "taxon_id": taxon_id,
        "quality_grade": "research",
        "photo_license": "cc0,cc-by",
        "photos": "true",
        "captive": "false",
        "per_page": 120,
        "order_by": "id",
        "order": "desc",
        "fields": "id,uri,observed_on,user.id,taxon.id,photos.id,photos.url,photos.license_code,photos.attribution",
    }
    if place_id is not None:
        filters["place_id"] = place_id
    if include_descendants:
        filters["fields"] += ",taxon.ancestor_ids"
    if before_id is not None:
        filters["id_below"] = before_id
    url = f"https://api.inaturalist.org/v2/observations?{urlencode(filters)}"
    try:
        response = read_public_url(url, MAX_METADATA_BYTES)
    except (URLError, TimeoutError):
        sleep(3)
        response = read_public_url(url, MAX_METADATA_BYTES)
    sleep(1)
    return json.loads(response)["results"]


def candidate_photos(observations, taxon_id, observers, authors, excluded, include_descendants=False):
    common_name, scientific_name = COLLECTION_TAXA[taxon_id]
    pending_observers, pending_authors = observers.copy(), authors.copy()
    for observation in observations:
        observer_id = observation["user"]["id"]
        if observer_id in excluded["observer_id"] or observation["id"] in excluded["observation_id"]:
            continue
        taxon = observation["taxon"]
        matches = taxon["id"] == taxon_id or (include_descendants and taxon_id in (taxon.get("ancestor_ids") or ()))
        if not matches or pending_observers[observer_id] >= MAX_PER_SPECIES_CONTRIBUTOR:
            continue
        for photo in observation["photos"]:
            license_code = photo.get("license_code")
            credit = photo.get("attribution")
            if license_code not in PHOTO_LICENSES or not credit:
                continue
            author_key = credit.split(", ", 1)[0].removeprefix("(c) ").removeprefix("© ").casefold().strip()
            if author_key in excluded["author_key"] or photo["id"] in excluded["photo_id"]:
                continue
            url = photo_preview(photo, size="small")
            if not url or not author_key or pending_authors[author_key] >= MAX_PER_SPECIES_CONTRIBUTOR:
                continue
            pending_observers[observer_id] += 1
            pending_authors[author_key] += 1
            yield {
                "taxon_id": taxon_id,
                **({"observed_taxon_id": taxon["id"]} if taxon["id"] != taxon_id else {}),
                "common_name": common_name,
                "scientific_name": scientific_name,
                "observation_id": observation["id"],
                "observation_url": observation["uri"],
                "observed_on": observation["observed_on"],
                "observer_id": observer_id,
                "author_key": author_key,
                "photo_id": photo["id"],
                "photo_url": f"https://www.inaturalist.org/photos/{photo['id']}",
                "license_code": license_code,
                "attribution": credit,
                "download_url": url,
                "file": f"{photo['id']}{Path(urlsplit(url).path).suffix.lower()}",
            }
            break


def difference_hash(image):
    pixels = image.convert("L").resize((9, 8), Image.Resampling.LANCZOS).tobytes()
    fingerprint = 0
    for row in range(8):
        for column in range(8):
            index = 9 * row + column
            fingerprint = (fingerprint << 1) | int(pixels[index] > pixels[index + 1])
    return fingerprint


def download(record, preview_cache):
    try:
        cached = preview_cache / record["file"] if preview_cache is not None else None
        if cached is not None and cached.is_file() and cached.stat().st_size <= MAX_PHOTO_BYTES:
            data = cached.read_bytes()
        else:
            data = read_public_url(record["download_url"], MAX_PHOTO_BYTES)
        with Image.open(BytesIO(data)) as source:
            if max(source.size) > 256 or min(source.size) < 96:
                return None
            image = ImageOps.exif_transpose(source)
            dimensions = list(image.size)
            fingerprint = difference_hash(image)
    except (OSError, ValueError):
        return None
    return data, dimensions, sha256(data).hexdigest(), fingerprint


def collect(output, photos_per_species, preview_cache, taxa, previous, place_id, max_pages, allow_shortfall,
            include_descendants=False):
    records = []
    rejected = Counter()
    excluded = {key: {row[key] for row in previous} for key in IDENTITY_KEYS}
    digests = {row["sha256"] for row in previous}
    fingerprints = {int(row["dhash"], 16) for row in previous if "dhash" in row}

    get_photo = partial(download, preview_cache=preview_cache)
    with ThreadPoolExecutor(max_workers=10) as workers:
        for taxon_id in taxa:
            common_name, _ = COLLECTION_TAXA[taxon_id]
            observers, authors = Counter(), Counter()
            before_id = None
            kept = 0
            for _ in range(max_pages):
                observations = load_observations(taxon_id, before_id, place_id, include_descendants)
                if not observations:
                    break
                before_id = observations[-1]["id"]
                candidates = list(candidate_photos(observations, taxon_id, observers, authors, excluded, include_descendants))
                batch = candidates[:photos_per_species - kept + 16]
                for record, result in zip(batch, workers.map(get_photo, batch)):
                    if result is None:
                        rejected["unavailable_or_invalid_preview"] += 1
                        continue
                    data, dimensions, digest, fingerprint = result
                    if digest in digests or any(
                        (fingerprint ^ other).bit_count() <= HASH_DISTANCE for other in fingerprints
                    ):
                        rejected["duplicate_candidate"] += 1
                        continue
                    saved = output / record["file"]
                    saved.write_bytes(data)
                    if preview_cache is not None:
                        cached = preview_cache / record["file"]
                        if not cached.exists():
                            cached.write_bytes(data)
                    records.append({
                        **record,
                        "sha256": digest,
                        "dhash": f"{fingerprint:016x}",
                        "dimensions": dimensions,
                    })
                    observers[record["observer_id"]] += 1
                    authors[record["author_key"]] += 1
                    digests.add(digest)
                    fingerprints.add(fingerprint)
                    kept += 1
                    if kept == photos_per_species:
                        break
                if kept == photos_per_species:
                    break
            if kept != photos_per_species:
                shortfall = (
                    f"{common_name}: found {kept} of {photos_per_species} eligible photos; "
                    f"downloaded candidates rejected so far: {dict(rejected)}"
                )
                if not allow_shortfall:
                    raise RuntimeError(shortfall)
                print(shortfall, flush=True)
            print(f"{common_name}: {kept} accepted", flush=True)

    if not records:
        raise RuntimeError("No eligible photos found")
    manifest = {
        "source": "iNaturalist",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "place_id": place_id,
        "purpose": "VIHANG transfer-learning photo intake",
        "excluded_prior_photos": len(previous),
        "target_per_species": photos_per_species,
        **({"include_descendants": True} if include_descendants else {}),
        "rejected_downloaded_candidates": dict(rejected),
        "photos": records,
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"{len(records)} photos. Rejected downloaded candidates: {dict(rejected)}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--photos-per-species", type=int, default=56, choices=range(1, 201), metavar="1..200")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--taxon-id", type=int, action="append", choices=COLLECTION_TAXA, help="Collect only these taxa")
    selection.add_argument("--academic-scope", action="store_true", help="Collect all 25 proposed species")
    region = parser.add_mutually_exclusive_group()
    region.add_argument("--place-id", type=int, default=INDIA, help="iNaturalist place ID")
    region.add_argument("--worldwide", action="store_true", help="Allow observations from any iNaturalist place")
    parser.add_argument("--max-pages", type=int, default=MAX_PAGES, choices=range(1, 21), metavar="1..20")
    parser.add_argument("--allow-shortfall", action="store_true", help="Keep eligible photos when some taxa miss the target")
    parser.add_argument("--include-descendants", action="store_true", help="Assign verified subspecies and forms to the selected parent species")
    parser.add_argument("--exclude-manifest", type=Path, action="append", default=[],
                        help="Exclude photo IDs, observation IDs, contributors and hashes from this earlier intake")
    parser.add_argument("--preview-cache", type=Path, help="Local directory for reusable small previews")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output directory")
    taxa = ACADEMIC_TAXA if args.academic_scope else dict.fromkeys(args.taxon_id or TAXA)
    previous = [row for path in args.exclude_manifest for row in json.loads(path.read_text())["photos"]]
    if args.preview_cache is not None:
        args.preview_cache.mkdir(parents=True, exist_ok=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as temporary:
        collection = Path(temporary) / "photos"
        collection.mkdir()
        collect(collection, args.photos_per_species, args.preview_cache, taxa, previous,
                None if args.worldwide else args.place_id,
                args.max_pages, args.allow_shortfall, args.include_descendants)
        collection.rename(args.output)


if __name__ == "__main__":
    main()
