"""Predict or abstain and generate a Grad-CAM overlay for the top candidate."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image, ImageOps
import torch
from torch.nn import functional as F

from pilot_model import image_tensor, prepare_image
from predict_pilot import load_classifier


def explain(model, image, temperature):
    activation = []

    def capture(module, inputs, output):
        activation.append(output)

    backbone = model[0]
    if hasattr(backbone, "encoder"):
        # Image tokens still contribute to the classification token before final attention.
        layer = backbone.encoder.layers[-1].ln_1
    else:
        layer = backbone.layer4 if hasattr(backbone, "layer4") else backbone.features
    hook = layer.register_forward_hook(capture)
    try:
        logits = model(image_tensor(image).unsqueeze(0).requires_grad_(True))
    finally:
        hook.remove()
    scores, labels = (logits.detach()[0] / temperature).softmax(0).topk(min(3, logits.shape[1]))
    features = activation[0]
    gradient, = torch.autograd.grad(logits[0, labels[0]], features)
    if features.ndim == 3:
        grid = backbone.image_size // backbone.patch_size
        features = features[:, 1:].unflatten(1, (grid, grid)).permute(0, 3, 1, 2)
        gradient = gradient[:, 1:].unflatten(1, (grid, grid)).permute(0, 3, 1, 2)
    heatmap = (features * gradient.mean(dim=(2, 3), keepdim=True)).sum(dim=1, keepdim=True).relu()
    heatmap = F.interpolate(heatmap, size=(image.height, image.width), mode="bilinear", align_corners=False)[0, 0]
    peak = heatmap.max().item()
    if not torch.isfinite(heatmap).all() or peak <= 0:
        return scores.tolist(), labels.tolist(), None
    pixels = (heatmap * (255 / peak)).clamp(0, 255).byte().flatten().tolist()
    mask = Image.frombytes("L", image.size, bytes(pixels))
    colors = ImageOps.colorize(mask, "#a13112", "#ffda53")
    overlay = Image.composite(colors, image, mask.point(lambda value: value * 0.68))
    return scores.tolist(), labels.tolist(), overlay


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("gate", type=Path)
    parser.add_argument("photo", type=Path)
    parser.add_argument("overlay", type=Path)
    args = parser.parse_args()
    gate = json.loads(args.gate.read_text())
    if sha256(args.checkpoint.read_bytes()).hexdigest() != gate["checkpoint_sha256"]:
        parser.error("Gate was fitted for a different checkpoint")
    model, classes = load_classifier(args.checkpoint)
    scores, labels, overlay = explain(model, prepare_image(args.photo), gate["temperature"])
    if overlay is not None:
        with args.overlay.open("xb") as handle:
            overlay.save(handle, format="PNG")
    print(json.dumps({
        "decision": "review" if scores[0] < gate["threshold"] else "candidate",
        "candidates": [{**classes[index], "score": score} for index, score in zip(labels, scores)],
        "overlay": str(args.overlay) if overlay is not None else None,
        "overlay_note": "Highlights areas that contributed to the leading class score.",
    }, indent=2))


if __name__ == "__main__":
    main()
