"""Join reviewed intakes for a grouped urban Observatory model run."""

import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from collect_pilot import HASH_DISTANCE, TAXA
from confidence_gate import load_rows
from evaluate_local import verify_holdout

URBAN_TAXA = {3017, 5268, 8031, 13858, 18911}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path, help="Frozen reviewed academic manifest")
    parser.add_argument("output", type=Path)
    parser.add_argument("--addition", type=Path, nargs=2, action="append", required=True,
                        metavar=("MANIFEST", "REVIEW"))
    parser.add_argument("--protect", type=Path, action="append", required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output directory")

    taxa = TAXA.keys() | URBAN_TAXA
    base = [row for row in json.loads(args.base.read_text())["photos"] if row["taxon_id"] in taxa]
    protected = [row for path in args.protect for row in json.loads(path.read_text())["photos"]]
    verify_holdout(base, protected)
    groups = [(args.base.parent, base), *(load_rows(*pair) for pair in args.addition)]
    kept = []
    observations, photo_ids, hashes, fingerprints = set(), set(), set(), set()
    skipped = 0
    for folder, rows in groups:
        verify_holdout(rows, protected)
        for row in rows:
            if row["taxon_id"] not in taxa:
                parser.error(f"Unexpected class {row['taxon_id']} in {folder}")
            fingerprint = int(row["dhash"], 16)
            if (row["photo_id"] in photo_ids or row["observation_id"] in observations
                or row["sha256"] in hashes
                or any((fingerprint ^ previous).bit_count() <= HASH_DISTANCE for previous in fingerprints)):
                skipped += 1
                continue
            filename = row["file"]
            photo = folder / filename
            if Path(filename).name != filename or sha256(photo.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError(f"Invalid file for photo {row['photo_id']}")
            kept.append((photo, row))
            observations.add(row["observation_id"])
            photo_ids.add(row["photo_id"])
            hashes.add(row["sha256"])
            fingerprints.add(fingerprint)

    counts = Counter(row["taxon_id"] for _, row in kept)
    shortfalls = {taxon: counts[taxon] for taxon in taxa if counts[taxon] < 30}
    if shortfalls:
        parser.error(f"Fewer than 30 reviewed photos for {shortfalls}")

    inputs = [args.base, *(path for pair in args.addition for path in pair), *args.protect]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as temporary:
        destination = Path(temporary) / "reviewed"
        destination.mkdir()
        for photo, row in kept:
            os.link(photo, destination / row["file"])
        (destination / "manifest.json").write_text(json.dumps({
            "purpose": "Reviewed urban Observatory classifier",
            "inputs_sha256": {str(path): sha256(path.read_bytes()).hexdigest() for path in inputs},
            "duplicates_removed": skipped,
            "photos": [row for _, row in kept],
        }, indent=2) + "\n")
        destination.rename(args.output)
    print(f"{len(kept)} reviewed photos; {skipped} duplicates excluded; class counts {dict(counts)}")


if __name__ == "__main__":
    main()
