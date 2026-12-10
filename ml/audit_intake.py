"""Audit one academic photo intake and prepare local sheets for visual review."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from collect_pilot import ACADEMIC_TAXA, COLLECTION_TAXA, HASH_DISTANCE, IDENTITY_KEYS
from inspect_pilot import PHOTO_LICENSES
from train_pilot import photographer_groups, write_json

SHEET_CAPACITY = 49


def inspect(manifest, protected, taxa=ACADEMIC_TAXA):
    directories = manifest.parent
    recorded = json.loads(manifest.read_text())["photos"]
    prior = [row for source in protected for row in json.loads(source.read_text())["photos"]]
    reserved = {key: {row[key] for row in prior} for key in (*IDENTITY_KEYS, "sha256")}
    fingerprints = {int(row["dhash"], 16) for row in prior}
    seen = {key: set() for key in ("photo_id", "observation_id", "sha256")}
    accepted = []
    flagged = {}
    for row in sorted(recorded, key=lambda item: item["photo_id"]):
        photo_id = row["photo_id"]
        problems = []
        if row["taxon_id"] not in taxa:
            problems.append("outside_candidate_scope")
        if row["license_code"] not in PHOTO_LICENSES or not row["attribution"].strip():
            problems.append("missing_license_or_credit")
        if any(row[key] in values for key, values in reserved.items()):
            problems.append("shares_protected_photo_or_contributor")
        if any(row[key] in values for key, values in seen.items()):
            problems.append("repeated_photo_observation_or_file")
        fingerprint = int(row["dhash"], 16)
        if any((fingerprint ^ earlier).bit_count() <= HASH_DISTANCE for earlier in fingerprints):
            problems.append("matches_protected_or_earlier_preview")

        filename = row["file"]
        path = directories / filename
        if Path(filename).name != filename or not path.is_file():
            problems.append("missing_or_invalid_file")
        else:
            try:
                if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
                    problems.append("sha256_mismatch")
                with Image.open(path) as photo:
                    photo.load()
                    if list(ImageOps.exif_transpose(photo).size) != row["dimensions"]:
                        problems.append("dimension_mismatch")
            except (OSError, ValueError):
                problems.append("unreadable_file")

        if problems:
            flagged[str(photo_id)] = problems
            continue
        for key, values in seen.items():
            values.add(row[key])
        fingerprints.add(fingerprint)
        accepted.append(row)
    return recorded, accepted, flagged


def sheet(directory, rows, destination):
    columns, cell_width, cell_height = 7, 145, 125
    height = (len(rows) + columns - 1) // columns
    canvas = Image.new("RGB", (columns * cell_width, height * cell_height), "#f3eee1")
    ink = ImageDraw.Draw(canvas)
    for index, row in enumerate(rows):
        x, y = index % columns * cell_width, index // columns * cell_height
        with Image.open(directory / row["file"]) as source:
            preview = ImageOps.contain(ImageOps.exif_transpose(source).convert("RGB"), (135, 101))
        canvas.paste(preview, (x + (cell_width - preview.width) // 2, y + 3))
        ink.text((x + 7, y + 106), str(row["photo_id"]), fill="#192921")
    canvas.save(destination, quality=90, optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--protect", type=Path, action="append", required=True)
    parser.add_argument("--sheets", action="store_true")
    parser.add_argument("--taxon-id", type=int, action="append", choices=COLLECTION_TAXA,
                        help="Use this explicitly selected scope instead of the academic scope")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output directory")
    taxa = ACADEMIC_TAXA if args.taxon_id is None else {taxon: COLLECTION_TAXA[taxon] for taxon in args.taxon_id}
    recorded, accepted, flagged = inspect(args.manifest, args.protect, taxa)
    groups = photographer_groups(accepted)
    groups_by_species = Counter(taxon for group in groups
                                for taxon in {row["taxon_id"] for row in group})
    original_counts = Counter(row["taxon_id"] for row in recorded)
    by_species = defaultdict(list)
    for row in accepted:
        by_species[row["taxon_id"]].append(row)

    args.output.mkdir(parents=True)
    per_species = []
    for taxon, (name, _) in taxa.items():
        rows = by_species[taxon]
        per_species.append({"taxon_id": taxon, "species": name,
                            "saved": original_counts[taxon], "passed_technical_checks": len(rows),
                            "independent_groups": groups_by_species[taxon],
                            "shortfall_to_100_candidates": max(0, 100 - len(rows))})
        if args.sheets:
            for start in range(0, len(rows), SHEET_CAPACITY):
                destination = args.output / f"{taxon}-{start // SHEET_CAPACITY + 1:02d}.jpg"
                sheet(args.manifest.parent, rows[start:start + SHEET_CAPACITY], destination)
    write_json(args.output / "audit.json", {
        "manifest_sha256": sha256(args.manifest.read_bytes()).hexdigest(),
        "protected_sha256": {str(path): sha256(path.read_bytes()).hexdigest() for path in args.protect},
        "recorded_candidates": len(recorded),
        "passed_technical_checks": len(accepted),
        "licenses": dict(Counter(row["license_code"] for row in accepted)),
        "photographer_groups": len(groups),
        "largest_photographer_group": max(map(len, groups), default=0),
        "visual_review": "pending",
        "per_species": per_species,
        "flagged_photo_ids": flagged,
    })
    print(f"{len(accepted)}/{len(recorded)} passed technical checks. Visual review is pending.")


if __name__ == "__main__":
    main()
