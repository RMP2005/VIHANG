"""Check an existing classifier against separately reviewed photos."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

import torch

from collect_pilot import HASH_DISTANCE, IDENTITY_KEYS
from pilot_model import read_image
from predict_pilot import load_classifier


def verify_holdout(rows, previous):
    for key in (*IDENTITY_KEYS, "sha256"):
        if {row[key] for row in rows} & {row[key] for row in previous}:
            raise ValueError(f"Evaluation overlaps a previous collection by {key}")
    previous_hashes = {int(row["dhash"], 16) for row in previous}
    for row in rows:
        fingerprint = int(row["dhash"], 16)
        if any((fingerprint ^ other).bit_count() <= HASH_DISTANCE for other in previous_hashes):
            raise ValueError(f"Possible duplicate in photo {row['photo_id']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--review", type=Path, required=True, help="JSON with the visually approved photo_ids")
    parser.add_argument("--exclude-manifest", type=Path, action="append", required=True)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    approved = set(json.loads(args.review.read_text())["photo_ids"])
    rows = [row for row in manifest["photos"] if row["photo_id"] in approved]
    if not rows or len(rows) != len(approved):
        parser.error("Review must select known photos from the evaluation manifest")
    previous = [row for path in args.exclude_manifest for row in json.loads(path.read_text())["photos"]]
    verify_holdout(rows, previous)
    model, classes = load_classifier(args.checkpoint)
    supported_taxa = {species["taxon_id"] for species in classes}
    predictions = []
    with torch.inference_mode():
        for row in rows:
            if row["taxon_id"] not in supported_taxa:
                parser.error(f"Photo {row['photo_id']} is outside this model's supported species")
            name = row["file"]
            if Path(name).name != name:
                parser.error("Photo filename must be relative to the manifest directory")
            path = args.manifest.parent / name
            if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
                parser.error(f"Photo {row['photo_id']} does not match its checksum")
            scores = model(read_image(path).unsqueeze(0))[0].softmax(0)
            index = scores.argmax().item()
            prediction = classes[index]
            predictions.append({
                "photo_id": row["photo_id"],
                "expected": row["common_name"],
                "predicted": prediction["common_name"],
                "correct": prediction["taxon_id"] == row["taxon_id"],
                "raw_score": scores[index].item(),
            })
    print(json.dumps({"place_id": manifest["place_id"], "predictions": predictions}, indent=2))


if __name__ == "__main__":
    main()
