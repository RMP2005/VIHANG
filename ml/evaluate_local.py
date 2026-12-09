"""Check an existing classifier against separately reviewed photos."""

import argparse
from collections import Counter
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


def summarize(predictions):
    actual = Counter(row["expected"] for row in predictions)
    predicted = Counter(row["predicted"] for row in predictions)
    correct = Counter(row["expected"] for row in predictions if row["correct"])
    per_species = {}
    for species, count in sorted(actual.items()):
        hits = correct[species]
        per_species[species] = {
            "tested": count,
            "correct": hits,
            "recall": hits / count,
            "f1": 2 * hits / (count + predicted[species]),
        }
    return {
        "tested": len(predictions),
        "correct": correct.total(),
        "accuracy": correct.total() / len(predictions),
        "top_5_accuracy": sum(row["top_5_correct"] for row in predictions) / len(predictions),
        "macro_f1_over_tested_species": sum(row["f1"] for row in per_species.values()) / len(per_species),
        "per_species": per_species,
    }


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
    paths = []
    for row in rows:
        if row["taxon_id"] not in supported_taxa:
            parser.error(f"Photo {row['photo_id']} is outside this model's supported species")
        name = row["file"]
        if Path(name).name != name:
            parser.error("Photo filename must be relative to the manifest directory")
        path = args.manifest.parent / name
        if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            parser.error(f"Photo {row['photo_id']} does not match its checksum")
        paths.append(path)

    predictions = []
    batch_size = 16
    with torch.inference_mode():
        for start in range(0, len(paths), batch_size):
            end = start + batch_size
            images = torch.stack([read_image(path) for path in paths[start:end]])
            scores, indices = model(images).softmax(dim=1).topk(min(5, len(classes)), dim=1)
            for row, ranked_scores, ranked_indices in zip(rows[start:end], scores.tolist(), indices.tolist()):
                ranked = [classes[index] for index in ranked_indices]
                prediction = ranked[0]
                predictions.append({
                    "photo_id": row["photo_id"],
                    "expected": row["common_name"],
                    "predicted": prediction["common_name"],
                    "correct": prediction["taxon_id"] == row["taxon_id"],
                    "top_5_correct": any(item["taxon_id"] == row["taxon_id"] for item in ranked),
                    "raw_score": ranked_scores[0],
                    "top_three": [{"species": item["common_name"], "score": score}
                                  for item, score in zip(ranked[:3], ranked_scores)],
                })
    print(json.dumps({
        "place_id": manifest["place_id"],
        "summary": summarize(predictions),
        "predictions": predictions,
    }, indent=2))


if __name__ == "__main__":
    main()
