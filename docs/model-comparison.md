# Six-species model comparison

On 10 Dec 2026, the expanded ResNet-50, EfficientNet-B0, ConvNeXt-Tiny and ViT-B/16 used the same 218 training photos, 39 validation photos and reviewed six-species evaluation photos. Each used an ImageNet-pretrained frozen backbone, a linear head, a seed of 24, the same normalized 224 × 224 inputs and training-only horizontal mirrors.

| Measure | ResNet-50 | EfficientNet-B0 | ConvNeXt-Tiny | ViT-B/16 |
| --- | ---: | ---: | ---: | ---: |
| Top-1 on the 78-photo comparison | 66/78 (84.6%) | 69/78 (88.5%) | 72/78 (92.3%) | 71/78 (91.0%) |
| Macro-F1 on the 78-photo comparison | 0.8244 | 0.8721 | 0.9213 | 0.9140 |
| Top-5 on the 78-photo comparison | 78/78 | 78/78 | 78/78 | 78/78 |
| Top-1 on the earlier 136-photo comparison | 119/136 (87.5%) | 120/136 (88.2%) | 126/136 (92.6%) | 120/136 (88.2%) |
| Macro-F1 on the earlier comparison | 0.8810 | 0.8848 | 0.9288 | 0.8836 |
| Top-5 on the earlier comparison | 134/136 | 136/136 | 136/136 | 136/136 |
| White-throated Kingfisher correct (78-photo batch) | 16/18 | 18/18 | 16/18 | 16/18 |
| Indian Peafowl correct (78-photo batch) | 14/15 | 11/15 | 14/15 | 13/15 |
| Warm CPU forward pass, median | 24.5 ms | 176.0 ms | 406.3 ms | 70.2 ms |
| Cached Torchvision backbone download | 102.5 MB | 21.4 MB | 114.4 MB | 346.3 MB |

The benchmark used batch size one, four CPU threads and the same 24 prepared images, interleaved across models. The model file sizes refer to cached official weights. The timings exclude preprocessing, Grad-CAM, model load and HTTP overhead.

Across the two archived batches, ConvNeXt recognized 198 of 214 photos, ViT recognized 191, EfficientNet recognized 189, and ResNet recognized 185. Both sets had already been used to compare ResNet checkpoints. With six classes, a top-five match excludes only the lowest-ranked class and offers little evidence of precise identification.

The checkpoint-specific ConvNeXt review rule accepted 44 of 78 known photos, all correct, and accepted 2 of 17 unsupported birds. The existing ResNet rule accepted 38 known photos, 37 correct, and zero unsupported birds in this batch. Keep ResNet active in the demo because it was faster on the project Mac and rejected more of these unsupported-species cases. Further comparison needs a new field evaluation and more independent unsupported taxa.

## Reproduce locally

Use the paths from the [kingfisher expansion run](phase-b-pilot.md#kingfisher-retraining-comparison) and retain its protected manifests. Add `--protect datasets/raw/inat-gate-known-v1/manifest.json` and set `--backbone` to `efficientnet_b0`, `convnext_tiny` or `vit_b_16` with a new run directory. Evaluate with `ml/evaluate_local.py` on each comparison manifest and its `--review` list, excluding the original, expansion and other reserved sets with repeated `--exclude-manifest` arguments. The ConvNeXt gate reused the [fixed calibration protocol](confidence-gate.md#decision-rule) with the ConvNeXt checkpoint and separate output files.

```sh
.venv/bin/python ml/benchmark_pilot.py \
  datasets/raw/inat-gate-known-v1/manifest.json datasets/manifests/gate-known-v1-review.json \
  runs/six-species-expansion-v1/head.pt runs/efficientnet-b0-v1/head.pt runs/convnext_tiny-v1/head.pt runs/vit_b_16-v1/head.pt
```

The raw model outputs are in `runs/six-species-expansion-v1/`, `runs/efficientnet-b0-v1/` `runs/convnext_tiny-v1/` and `runs/vit_b_16-v1/`. The original baseline evaluation is in `runs/confidence-gate-v1/expanded-known.json`. The official Torchvision weights were hash-verified on download. [EfficientNet-B0 weights](https://docs.pytorch.org/vision/main/models/generated/torchvision.models.efficientnet_b0.html), [ConvNeXt-Tiny weights](https://docs.pytorch.org/vision/main/models/generated/torchvision.models.convnext_tiny.html). [ViT-B/16 weights](https://docs.pytorch.org/vision/main/models/generated/torchvision.models.vit_b_16.html).
