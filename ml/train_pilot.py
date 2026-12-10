"""Train and evaluate a frozen ResNet-50 classifier head on a disjoint photo split."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset, TensorDataset
import torchvision

from pilot_model import BACKBONE_WEIGHTS, PREPROCESS, load_backbone, read_image

SPLITS = ("train", "validation", "test")
BATCH_SIZE = 24
LEARNING_RATE = 0.005
WEIGHT_DECAY = 0.01


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def photographer_groups(records):
    parents = list(range(len(records)))

    def root(index):
        while parents[index] != index:
            parents[index] = parents[parents[index]]
            index = parents[index]
        return index

    first_record = {}
    for index, row in enumerate(records):
        for key in ("observer_id", "author_key"):
            identity = (key, row[key])
            peer = first_record.setdefault(identity, index)
            parents[root(index)] = root(peer)
    groups = defaultdict(list)
    for index, row in enumerate(records):
        groups[root(index)].append(row)
    return list(groups.values())


def assign_groups(records, seed):
    desired = {split: Counter() for split in SPLITS}
    for index, count in Counter(row["class_index"] for row in records).items():
        train = round(count * 0.70)
        validation = (count - train) // 2
        for split, size in zip(SPLITS, (train, validation, count - train - validation)):
            desired[split][index] = size

    groups = photographer_groups(records)
    Random(seed).shuffle(groups)
    groups.sort(key=len, reverse=True)
    partitions = {split: [] for split in SPLITS}
    assigned = {split: Counter() for split in SPLITS}
    for group in groups:
        class_counts = Counter(row["class_index"] for row in group)

        def allocation_cost(split):
            cost = 0.0
            for index, count in class_counts.items():
                target = desired[split][index]
                offset = assigned[split][index] - target
                cost += ((offset + count) ** 2 - offset ** 2) / target
            return cost

        split = min(SPLITS, key=allocation_cost)
        group_id = min(row["photo_id"] for row in group)
        partitions[split].extend({**row, "photographer_group": group_id} for row in group)
        assigned[split].update(class_counts)

    if any(set(assigned[split]) != set(desired[split]) for split in SPLITS):
        raise ValueError("Some classes have too few independent groups for a three-way split")
    return partitions


def prepare_splits(manifest_path, excluded, seed):
    photos = sorted(json.loads(manifest_path.read_text())["photos"], key=lambda photo: photo["photo_id"])
    photo_ids = {row["photo_id"] for row in photos}
    if excluded - photo_ids:
        raise ValueError("A photo ID from the exclusion list is missing from the manifest")
    records = [row for row in photos if row["photo_id"] not in excluded]
    for key in ("photo_id", "observation_id", "sha256"):
        if len({row[key] for row in records}) != len(records):
            raise ValueError(f"The pilot requires unique {key} values across all partitions")
    for row in records:
        if row["license_code"] not in {"cc0", "cc-by"} or not row["attribution"]:
            raise ValueError(f"Missing supported license or attribution for photo {row['photo_id']}")
        name = row["file"]
        if Path(name).name != name or sha256((manifest_path.parent / name).read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"Photo {row['photo_id']} does not match the source manifest")

    classes = []
    indexed = []
    for index, taxon in enumerate(sorted({row["taxon_id"] for row in photos})):
        group = [row for row in records if row["taxon_id"] == taxon]
        if len(group) < 30:
            raise ValueError(f"Taxon {taxon} has fewer than 30 usable photos")
        example = group[0]
        classes.append({key: example[key] for key in ("taxon_id", "common_name", "scientific_name")})
        indexed.extend({**row, "class_index": index} for row in group)
    return classes, assign_groups(indexed, seed)


class PhotoDataset(Dataset):
    def __init__(self, directory, records):
        self.directory = directory
        self.records = records

    def __len__(self):
        return len(self.records)

    def __getitem__(self, index):
        record = self.records[index]
        return read_image(self.directory / record["file"]), record["class_index"]


@torch.no_grad()
def extract(backbone, directory, records, device, mirror=False):
    batches = DataLoader(PhotoDataset(directory, records), batch_size=BATCH_SIZE)
    features, labels = [], []
    for images, targets in batches:
        images = images.to(device)
        features.append(backbone(images).cpu())
        labels.append(targets)
        if mirror:
            features.append(backbone(images.flip(-1)).cpu())
            labels.append(targets)
    return torch.cat(features), torch.cat(labels)


def summarize(logits, targets, classes):
    n = len(classes)
    predicted = logits.argmax(dim=1)
    matrix = torch.bincount(targets * n + predicted, minlength=n * n).reshape(n, n).tolist()
    per_class = []
    for index, species in enumerate(classes):
        total = sum(matrix[index])
        guesses = sum(row[index] for row in matrix)
        correct = matrix[index][index]
        per_class.append({
            **species,
            "support": total,
            "precision": correct / max(guesses, 1),
            "recall": correct / max(total, 1),
            "f1": 2 * correct / max(total + guesses, 1),
        })
    return {
        "accuracy": predicted.eq(targets).float().mean().item(),
        "top_5_accuracy": logits.topk(min(5, n), dim=1).indices.eq(targets[:, None]).any(dim=1).float().mean().item(),
        "macro_precision": sum(item["precision"] for item in per_class) / n,
        "macro_recall": sum(item["recall"] for item in per_class) / n,
        "macro_f1": sum(item["f1"] for item in per_class) / n,
        "confusion_matrix": matrix,
        "per_class": per_class,
    }


def fit(train, validation, classes, epochs, seed):
    torch.manual_seed(seed)
    head = nn.Linear(train[0].shape[1], len(classes))
    optimizer = torch.optim.AdamW(head.parameters(), lr=LEARNING_RATE, weight_decay=WEIGHT_DECAY)
    loss_function = nn.CrossEntropyLoss()
    batches = DataLoader(
        TensorDataset(*train), batch_size=32, shuffle=True, generator=torch.Generator().manual_seed(seed)
    )
    best_score = (-1.0, float("-inf"))
    history = []
    for epoch in range(1, epochs + 1):
        loss_sum = 0.0
        for features, labels in batches:
            optimizer.zero_grad()
            loss = loss_function(head(features), labels)
            loss.backward()
            optimizer.step()
            loss_sum += loss.item() * len(labels)
        with torch.no_grad():
            validation_logits = head(validation[0])
            validation_loss = loss_function(validation_logits, validation[1]).item()
            f1 = summarize(validation_logits, validation[1], classes)["macro_f1"]
        history.append({
            "epoch": epoch,
            "train_loss": loss_sum / len(train[1]),
            "validation_loss": validation_loss,
            "validation_macro_f1": f1,
        })
        score = (f1, -validation_loss)
        if score > best_score:
            best_score = score
            best_epoch = epoch
            best_weights = {name: value.detach().clone() for name, value in head.state_dict().items()}
    head.load_state_dict(best_weights)
    return head.eval(), best_epoch, history


def evaluate(head, test, records, classes):
    with torch.no_grad():
        logits = head(test[0])
        metrics = summarize(logits, test[1], classes)
        scores, indices = logits.softmax(dim=1).topk(min(3, len(classes)), dim=1)
    predictions = []
    for record, ranked_indices, ranked_scores in zip(records, indices.tolist(), scores.tolist()):
        predictions.append({
            "photo_id": record["photo_id"],
            "file": record["file"],
            "true_class": record["common_name"],
            "top_three": [
                {"species": classes[index]["common_name"], "score": score}
                for index, score in zip(ranked_indices, ranked_scores)
            ],
        })
    return metrics, predictions


def run(args, output):
    excluded = set(json.loads(args.exclude.read_text())["exclude_photo_ids"]) if args.exclude else set()
    classes, records = prepare_splits(args.manifest, excluded, args.seed)
    split_counts = {key: dict(Counter(row["common_name"] for row in value)) for key, value in records.items()}
    print("Split counts:", json.dumps(split_counts), flush=True)
    device = ("mps" if torch.backends.mps.is_available() else "cpu") if args.device == "auto" else args.device
    backbone = load_backbone(device, args.backbone)
    weights = BACKBONE_WEIGHTS[args.backbone]
    root = args.manifest.parent
    train = extract(backbone, root, records["train"], device, mirror=True)
    validation = extract(backbone, root, records["validation"], device)
    print(f"Training on {len(train[1])} feature vectors extracted with {device}", flush=True)
    head, best_epoch, history = fit(train, validation, classes, args.epochs, args.seed)
    test = extract(backbone, root, records["test"], device)
    metrics, predictions = evaluate(head, test, records["test"], classes)
    write_json(output / "split.json", {"seed": args.seed, "classes": classes, "partitions": records})
    write_json(output / "test_predictions.json", predictions)
    write_json(output / "metrics.json", {
        "model": f"{args.backbone} {weights.name}, frozen backbone, linear head",
        "seed": args.seed,
        "manifest_sha256": sha256(args.manifest.read_bytes()).hexdigest(),
        "split_counts": split_counts,
        "excluded_photo_ids": sorted(excluded),
        "preprocess": PREPROCESS,
        "train_only_augmentation": "horizontal mirror",
        "backbone_device": device,
        "head_device": "cpu",
        "torch_version": str(torch.__version__),
        "torchvision_version": str(torchvision.__version__),
        "learning_rate": LEARNING_RATE,
        "weight_decay": WEIGHT_DECAY,
        "epochs": args.epochs,
        "selected_epoch": best_epoch,
        "history": history,
        "test": metrics,
    })
    torch.save({
        "backbone": args.backbone,
        "backbone_weights": weights.name,
        "preprocess": PREPROCESS,
        "classes": classes,
        "head": head.state_dict(),
        "feature_size": head.in_features,
    }, output / "head.pt")
    print(f"Test accuracy {metrics['accuracy']:.1%}; macro F1 {metrics['macro_f1']:.3f}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--exclude", type=Path, help="Local JSON with an exclude_photo_ids array")
    parser.add_argument("--seed", type=int, default=24)
    parser.add_argument("--epochs", type=int, choices=range(1, 41), default=20, metavar="1..40")
    parser.add_argument("--device", choices=("auto", "cpu", "mps"), default="auto")
    parser.add_argument("--backbone", choices=BACKBONE_WEIGHTS, default="resnet50")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output directory")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as temporary:
        run_dir = Path(temporary) / "run"
        run_dir.mkdir()
        run(args, run_dir)
        run_dir.rename(args.output)


if __name__ == "__main__":
    main()
