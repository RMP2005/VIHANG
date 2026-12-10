"""Freeze explicitly screened contact-sheet selections for the grouped baseline."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from audit_intake import SHEET_CAPACITY
from collect_pilot import ACADEMIC_TAXA, HASH_DISTANCE
from evaluate_local import verify_holdout
from train_pilot import photographer_groups, prepare_splits, write_json


def reviewed_rows(manifest_path, audit_path, review_path):
    source = json.loads(manifest_path.read_text())
    audit = json.loads(audit_path.read_text())
    review = json.loads(review_path.read_text())
    digest = sha256(manifest_path.read_bytes()).hexdigest()
    if audit["manifest_sha256"] != digest or review["manifest_sha256"] != digest:
        raise ValueError(f"Audit or visual review does not belong to {manifest_path}")
    taxa = defaultdict(list)
    for row in sorted(source["photos"], key=lambda item: item["photo_id"]):
        if str(row["photo_id"]) not in audit["flagged_photo_ids"]:
            taxa[row["taxon_id"]].append(row)
    selected = []
    for sheet, flags in review["defer_photo_ids_by_sheet"].items():
        taxon, page = map(int, sheet.split("-"))
        rows = taxa[taxon][(page - 1) * SHEET_CAPACITY:page * SHEET_CAPACITY]
        if page < 1 or not rows or set(flags) - {row["photo_id"] for row in rows}:
            raise ValueError(f"Invalid page or excluded photo IDs in {sheet}")
        selected.extend((manifest_path.parent / row["file"], row)
                        for row in rows if row["photo_id"] not in flags)
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--intake", nargs=3, type=Path, metavar=("MANIFEST", "AUDIT", "REVIEW"),
                        action="append", required=True)
    parser.add_argument("--protect", type=Path, action="append", required=True)
    parser.add_argument("--seed", type=int, default=24)
    parser.add_argument("--subset-experiment", action="store_true",
                        help="Freeze only sufficiently represented taxa for a separate interim experiment")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output directory")

    files = [record for intake in args.intake for record in reviewed_rows(*intake)]
    selected = [row for _, row in files]
    reserved = [row for path in args.protect for row in json.loads(path.read_text())["photos"]]
    verify_holdout(selected, reserved)
    for key in ("photo_id", "observation_id", "sha256", "file"):
        if len({row[key] for row in selected}) != len(selected):
            parser.error(f"The combined reviews share a {key}")
    fingerprints = set()
    for row in selected:
        value = int(row["dhash"], 16)
        if any((value ^ prior).bit_count() <= HASH_DISTANCE for prior in fingerprints):
            parser.error(f"The combined reviews contain a possible repeat of photo {row['photo_id']}")
        fingerprints.add(value)
    if not {row["taxon_id"] for row in selected} <= ACADEMIC_TAXA.keys():
        parser.error("The intake includes an unapproved candidate taxon ID")

    counts = Counter(row["taxon_id"] for row in selected)
    groups = Counter(taxon for group in photographer_groups(selected) for taxon in {row["taxon_id"] for row in group})
    blocked = {taxon: name for taxon, (name, _) in ACADEMIC_TAXA.items()
               if counts[taxon] < 30 or groups[taxon] < 3}
    print(json.dumps({"visually_retained": len(selected), "below_split_minimum": list(blocked.values()),
                      "per_species": {name: {"photos": counts[taxon], "groups": groups[taxon]}
                                      for taxon, (name, _) in ACADEMIC_TAXA.items()}}, indent=2))
    if blocked and not args.subset_experiment:
        parser.exit(2, "The 25-species training minimum is not met. No training snapshot was written.\n")
    files = [(path, row) for path, row in files if row["taxon_id"] not in blocked]
    selected = [row for _, row in files]
    if len({row["taxon_id"] for row in selected}) < 2:
        parser.error("At least two eligible taxa are required for a classifier experiment")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as temp:
        staged = Path(temp) / "reviewed"
        staged.mkdir()
        for path, row in files:
            name = row["file"]
            if Path(name).name != name:
                parser.error("Unsafe filename in a source manifest")
            copyfile(path, staged / name)
        manifest = staged / "manifest.json"
        write_json(manifest, {
            "purpose": "Interim reviewed subset experiment" if blocked else "Reviewed 25-species dataset",
            "omitted_taxa": list(blocked.values()),
            "inputs_sha256": {str(path): sha256(path.read_bytes()).hexdigest()
                              for intake in args.intake for path in intake},
            "protected_sha256": {str(path): sha256(path.read_bytes()).hexdigest() for path in args.protect},
            "photos": selected,
        })
        classes, partitions = prepare_splits(manifest, set(), args.seed)
        write_json(staged / "split-preview.json", {
            "seed": args.seed, "classes": classes,
            "counts": {split: dict(Counter(row["common_name"] for row in rows))
                       for split, rows in partitions.items()},
        })
        staged.rename(args.output)


if __name__ == "__main__":
    main()
