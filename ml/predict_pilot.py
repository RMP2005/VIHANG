"""Display the three highest scores from a saved six-species pilot classifier."""

import argparse
import json
from pathlib import Path

import torch
from torch import nn

from pilot_model import BACKBONE_WEIGHTS, PREPROCESS, load_backbone, read_image


def load_classifier(checkpoint):
    bundle = torch.load(checkpoint, map_location="cpu", weights_only=True)
    architecture = bundle.get("backbone", "resnet50")
    weights = BACKBONE_WEIGHTS.get(architecture)
    if weights is None or bundle["backbone_weights"] != weights.name or bundle["preprocess"] != PREPROCESS:
        raise ValueError("The checkpoint uses an unsupported backbone or image recipe")
    classes = bundle["classes"]
    backbone = load_backbone("cpu", architecture)
    head = nn.Linear(bundle["feature_size"], len(classes))
    head.load_state_dict(bundle["head"])
    return nn.Sequential(backbone, head).eval(), classes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("image", type=Path)
    args = parser.parse_args()
    model, classes = load_classifier(args.checkpoint)
    with torch.inference_mode():
        scores, indices = model(read_image(args.image).unsqueeze(0))[0].softmax(0).topk(min(3, len(classes)))
    print(json.dumps({
        "scope": "Six training classes. Scores are uncalibrated and unsupported inputs are not rejected.",
        "predictions": [
            {**classes[index], "score": score} for index, score in zip(indices.tolist(), scores.tolist())
        ],
    }, indent=2))


if __name__ == "__main__":
    main()
