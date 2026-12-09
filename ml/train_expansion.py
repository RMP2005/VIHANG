"""Fit a challenger with reviewed training additions and the existing validation split."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import torch

from collect_pilot import PHOTO_LICENSES
from evaluate_local import verify_holdout
from pilot_model import BACKBONE_WEIGHTS, PREPROCESS, load_backbone
from train_pilot import extract, fit, write_json


def fingerprint(path):
    return sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text())


def train(args, output):
    baseline = read_json(args.baseline_split)
    classes = baseline["classes"]
    partitions = baseline["partitions"]
    indexed = {species["taxon_id"]: index for index, species in enumerate(classes)}
    photos = read_json(args.additions)["photos"]
    excluded = set(read_json(args.review)["exclude_photo_ids"])
    if not excluded.issubset({photo["photo_id"] for photo in photos}):
        raise ValueError("Review contains a photo ID absent from the training additions")
    extra = [{**row, "class_index": indexed[row["taxon_id"]]}
             for row in photos if row["photo_id"] not in excluded]
    if not extra:
        raise ValueError("No training additions remain after review")
    protected = [row for rows in partitions.values() for row in rows]
    protected.extend(row for path in args.protect for row in read_json(path)["photos"])
    verify_holdout(extra, protected)
    for key in ("photo_id", "observation_id", "sha256"):
        if len({row[key] for row in extra}) != len(extra):
            raise ValueError(f"The additions repeat a {key}")
    for directory, rows in (
        (args.original_manifest.parent, [*partitions["train"], *partitions["validation"]]),
        (args.additions.parent, extra),
    ):
        for row in rows:
            name = row["file"]
            if (row["license_code"] not in PHOTO_LICENSES or not row["attribution"]
                or Path(name).name != name or fingerprint(directory / name) != row["sha256"]):
                raise ValueError(f"Unverified file or license for photo {row['photo_id']}")

    backbone = load_backbone(args.device, args.backbone)
    original = extract(backbone, args.original_manifest.parent, partitions["train"], args.device, mirror=True)
    additions = extract(backbone, args.additions.parent, extra, args.device, mirror=True)
    validation = extract(backbone, args.original_manifest.parent, partitions["validation"], args.device)
    training = tuple(torch.cat((left, right)) for left, right in zip(original, additions))
    head, epoch, history = fit(training, validation, classes, args.epochs, baseline["seed"])

    torch.save({"backbone": args.backbone, "backbone_weights": BACKBONE_WEIGHTS[args.backbone].name,
                "preprocess": PREPROCESS, "classes": classes,
                "head": head.state_dict(), "feature_size": head.in_features}, output / "head.pt")
    write_json(output / "training.json", {
        "backbone": args.backbone,
        "baseline_split_sha256": fingerprint(args.baseline_split),
        "original_manifest_sha256": fingerprint(args.original_manifest),
        "addition_manifest_sha256": fingerprint(args.additions),
        "review_sha256": fingerprint(args.review),
        "protected_manifest_sha256": [fingerprint(path) for path in args.protect],
        "addition_photo_ids": [row["photo_id"] for row in extra],
        "train_photos": len(partitions["train"]) + len(extra),
        "validation_photos": len(partitions["validation"]),
        "additions_by_species": dict(Counter(row["common_name"] for row in extra)),
        "seed": baseline["seed"], "device": args.device, "selected_epoch": epoch, "history": history,
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline_split", type=Path)
    parser.add_argument("original_manifest", type=Path)
    parser.add_argument("additions", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--protect", type=Path, action="append", required=True)
    parser.add_argument("--device", choices=("cpu", "mps"), default="cpu")
    parser.add_argument("--backbone", choices=BACKBONE_WEIGHTS, default="resnet50")
    parser.add_argument("--epochs", type=int, choices=range(1, 41), default=20, metavar="1..40")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output directory")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as temporary:
        run = Path(temporary) / "run"
        run.mkdir()
        train(args, run)
        run.rename(args.output)


if __name__ == "__main__":
    main()
