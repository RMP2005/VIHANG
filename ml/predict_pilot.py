"""Display the three highest scores from a saved six-species pilot classifier."""

import argparse
import json
from pathlib import Path

import torch
from torch import nn

from pilot_model import PREPROCESS, WEIGHTS, load_backbone, read_image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("image", type=Path)
    args = parser.parse_args()
    bundle = torch.load(args.checkpoint, map_location="cpu", weights_only=True)
    if bundle["backbone_weights"] != WEIGHTS.name or bundle["preprocess"] != PREPROCESS:
        parser.error("The checkpoint uses an unsupported backbone or image recipe")
    classes = bundle["classes"]
    backbone = load_backbone("cpu")
    head = nn.Linear(bundle["feature_size"], len(classes))
    head.load_state_dict(bundle["head"])
    head.eval()
    with torch.inference_mode():
        features = backbone(read_image(args.image).unsqueeze(0))
        scores, indices = head(features)[0].softmax(0).topk(min(3, len(classes)))
    print(json.dumps({
        "scope": "Six training classes. Scores are uncalibrated and unsupported inputs are not rejected.",
        "predictions": [
            {**classes[index], "score": score} for index, score in zip(indices.tolist(), scores.tolist())
        ],
    }, indent=2))


if __name__ == "__main__":
    main()
