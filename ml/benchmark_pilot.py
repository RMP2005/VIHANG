"""Measure warm CPU forward latency for saved pilot checkpoints."""

import argparse
import json
from pathlib import Path
from statistics import median
from time import perf_counter

import torch

from confidence_gate import load_rows
from pilot_model import BACKBONE_WEIGHTS, CACHE, read_image
from predict_pilot import load_classifier


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("checkpoints", type=Path, nargs="+")
    args = parser.parse_args()
    directory, rows = load_rows(args.manifest, args.review)
    sample = rows[::max(1, len(rows) // 24)][:24]
    images = [read_image(directory / row["file"]).unsqueeze(0) for row in sample]
    torch.set_num_threads(4)
    models = [load_classifier(path)[0] for path in args.checkpoints]
    timings = [[] for _ in models]
    with torch.inference_mode():
        for model in models:
            for image in images[:3]:
                model(image)
        for image in images:
            for model, times in zip(models, timings):
                start = perf_counter()
                model(image)
                times.append((perf_counter() - start) * 1000)

    results = []
    for path, times in zip(args.checkpoints, timings):
        architecture = torch.load(path, map_location="cpu", weights_only=True).get("backbone", "resnet50")
        weights = BACKBONE_WEIGHTS[architecture]
        cache_path = CACHE / "checkpoints" / weights.url.rsplit("/", 1)[-1]
        results.append({"checkpoint": str(path), "architecture": architecture,
                        "median_cpu_ms": median(times), "backbone_bytes": cache_path.stat().st_size})
    print(json.dumps({"batch_size": 1, "cpu_threads": torch.get_num_threads(),
                      "measured_photos": len(images), "models": results}, indent=2))


if __name__ == "__main__":
    main()
