"""Shared image preparation and model loading for the six-species pilot."""

from pathlib import Path

from PIL import Image, ImageOps
import torch
from torch import nn
from torchvision.models import (
    ConvNeXt_Tiny_Weights,
    EfficientNet_B0_Weights,
    ResNet50_Weights,
    ViT_B_16_Weights,
    convnext_tiny,
    efficientnet_b0,
    resnet50,
    vit_b_16,
)
from torchvision.transforms import functional as transforms

WEIGHTS = ResNet50_Weights.IMAGENET1K_V2
BACKBONE_WEIGHTS = {
    "resnet50": WEIGHTS,
    "efficientnet_b0": EfficientNet_B0_Weights.IMAGENET1K_V1,
    "convnext_tiny": ConvNeXt_Tiny_Weights.IMAGENET1K_V1,
    "vit_b_16": ViT_B_16_Weights.IMAGENET1K_V1,
}
PREPROCESS = {
    "size": 224,
    "padding_rgb": [124, 116, 104],
    "mean": WEIGHTS.transforms().mean,
    "std": WEIGHTS.transforms().std,
    "recipe": "EXIF orientation, RGB, aspect-preserving bilinear resize and square padding",
}
CACHE = Path(__file__).resolve().parents[1] / "models" / "torch-hub" / "hub"


def prepare_image(path):
    with Image.open(path) as image:
        return prepare_rgb(image)


def prepare_rgb(image):
    oriented = ImageOps.exif_transpose(image).convert("RGB")
    side = PREPROCESS["size"]
    return ImageOps.pad(
        oriented, (side, side), Image.Resampling.BILINEAR, color=tuple(PREPROCESS["padding_rgb"])
    )


def image_tensor(image):
    return transforms.normalize(transforms.to_tensor(image), PREPROCESS["mean"], PREPROCESS["std"])


def read_image(path):
    return image_tensor(prepare_image(path))


def load_backbone(device, architecture="resnet50"):
    torch.hub.set_dir(str(CACHE))
    weights = BACKBONE_WEIGHTS[architecture]
    if architecture == "resnet50":
        backbone = resnet50(weights=weights)
        backbone.fc = nn.Identity()
    elif architecture == "efficientnet_b0":
        backbone = efficientnet_b0(weights=weights)
        backbone.classifier = nn.Identity()
    elif architecture == "convnext_tiny":
        backbone = convnext_tiny(weights=weights)
        # Keep the normalization and flattening that follow global pooling.
        backbone.classifier[-1] = nn.Identity()
    else:
        backbone = vit_b_16(weights=weights)
        backbone.heads = nn.Identity()
    return backbone.eval().requires_grad_(False).to(device)
