"""Fit an abstention rule and evaluate it on separate known and unknown photos."""

import argparse
from itertools import combinations
import json
from pathlib import Path

import torch
from torch.nn import functional as F

from evaluate_local import verify_holdout
from pilot_model import read_image
from predict_pilot import load_classifier
from train_expansion import fingerprint


def load_rows(manifest, review):
    entries = json.loads(manifest.read_text())["photos"]
    approved = set(json.loads(review.read_text())["photo_ids"])
    rows = [row for row in entries if row["photo_id"] in approved]
    if not rows or len(rows) != len(approved):
        raise ValueError("Review must select distinct photos from its manifest")
    return manifest.parent, rows


@torch.inference_mode()
def logits_for(model, directory, rows):
    chunks = []
    for first in range(0, len(rows), 16):
        tensors = []
        for row in rows[first:first + 16]:
            filename = row["file"]
            path = directory / filename
            if Path(filename).name != filename or fingerprint(path) != row["sha256"]:
                raise ValueError(f"Invalid photo file for {row['photo_id']}")
            tensors.append(read_image(path))
        chunks.append(model(torch.stack(tensors)))
    return torch.cat(chunks)


def choose_temperature(logits, targets):
    temperatures = sorted({1., *[float(x) for x in torch.logspace(-0.6, 0.6, 49)]})
    return min(temperatures, key=lambda temp: F.cross_entropy(logits / temp, targets).item())


def confidence(logits, temperature):
    return (logits / temperature).softmax(dim=1).amax(dim=1)


def choose_threshold(known, unknown):
    # Predeclare the tradeoff. Aim to recognize as many known examples as possible
    # while accepting at most 20% of calibration examples from unseen species.
    candidates = sorted({0., 1.000001, *known.tolist(), *unknown.tolist()})
    allowed = [x for x in candidates if int((unknown >= x).sum()) * 5 <= len(unknown)]
    return max(allowed, key=lambda x: (int((known >= x).sum()), int((unknown < x).sum()), -x))


def evaluate(known, labels, unknown, temperature, threshold):
    accepted = confidence(known, temperature) >= threshold
    correct = known.argmax(dim=1) == labels
    return {
        "known_total": len(known),
        "known_correct_without_gate": int(correct.sum()),
        "known_accepted": int(accepted.sum()),
        "accepted_correct": int((accepted & correct).sum()),
        "unknown_total": len(unknown),
        "unknown_accepted": int((confidence(unknown, temperature) >= threshold).sum()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("original_manifest", type=Path)
    parser.add_argument("original_split", type=Path)
    parser.add_argument("--unknown-calibration", type=Path, nargs=2, required=True)
    parser.add_argument("--known-test", type=Path, nargs=2, required=True)
    parser.add_argument("--unknown-test", type=Path, nargs=2, required=True)
    parser.add_argument("--protect", type=Path, action="append", required=True)
    args = parser.parse_args()

    split = json.loads(args.original_split.read_text())
    parts = split["partitions"]
    validation = args.original_manifest.parent, parts["validation"]
    unknown_calibration = load_rows(*args.unknown_calibration)
    known_test = load_rows(*args.known_test)
    unknown_test = load_rows(*args.unknown_test)
    fresh = unknown_calibration, known_test, unknown_test
    protected = [row for part in parts.values() for row in part]
    protected.extend(row for path in args.protect for row in json.loads(path.read_text())["photos"])
    for _, rows in fresh:
        verify_holdout(rows, protected)
    for (_, one), (_, other) in combinations(fresh, 2):
        verify_holdout(one, other)
    model, classes = load_classifier(args.checkpoint)
    if classes != split["classes"]:
        parser.error("Checkpoint labels differ from the saved split")
    class_indices = {row["taxon_id"]: i for i, row in enumerate(classes)}

    def targets(rows):
        return torch.tensor([class_indices[row["taxon_id"]] for row in rows])

    calibration_taxa = {row["taxon_id"] for row in unknown_calibration[1]}
    test_taxa = {row["taxon_id"] for row in unknown_test[1]}
    if calibration_taxa & test_taxa or (calibration_taxa | test_taxa) & class_indices.keys():
        parser.error("Unknown calibration and test taxa must be distinct and outside the checkpoint's labels")
    validation_logits = logits_for(model, *validation)
    validation_labels = targets(validation[1])
    calibration_logits = logits_for(model, *unknown_calibration)
    temp = choose_temperature(validation_logits, validation_labels)
    threshold = choose_threshold(confidence(validation_logits, temp), confidence(calibration_logits, temp))
    known_logits = logits_for(model, *known_test)
    unknown_logits = logits_for(model, *unknown_test)

    def scores_by_photo(rows, logits):
        scores, predicted = (logits / temp).softmax(dim=1).max(dim=1)
        return [
            {"photo_id": row["photo_id"], "expected": row["common_name"],
             "leading_candidate": classes[index]["common_name"], "score": score,
             "accepted": score >= threshold}
            for row, score, index in zip(rows, scores.tolist(), predicted.tolist())
        ]

    print(json.dumps({
        "checkpoint_sha256": fingerprint(args.checkpoint),
        "original_split_sha256": fingerprint(args.original_split),
        "inputs_sha256": [fingerprint(path) for pair in
                          (args.unknown_calibration, args.known_test, args.unknown_test) for path in pair],
        "temperature": temp, "threshold": threshold,
        "validation_log_loss_before": F.cross_entropy(validation_logits, validation_labels).item(),
        "validation_log_loss_after": F.cross_entropy(validation_logits / temp, validation_labels).item(),
        "calibration": evaluate(validation_logits, validation_labels, calibration_logits, temp, threshold),
        "test": evaluate(known_logits, targets(known_test[1]), unknown_logits, temp, threshold),
        "test_predictions": {
            "known": scores_by_photo(known_test[1], known_logits),
            "unknown": scores_by_photo(unknown_test[1], unknown_logits),
        },
    }, indent=2))


if __name__ == "__main__":
    main()
