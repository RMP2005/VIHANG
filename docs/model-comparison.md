# Six-species model comparison

On 10 Dec 2026, the expanded ResNet-50 and EfficientNet-B0 used the same 218 training photos, 39 validation photos and 78 reviewed known-species comparison photos. Both used ImageNet-pretrained frozen backbones, a linear head, a seed of 24, the same normalized 224 × 224 inputs and training-only horizontal mirrors.

| Measure | ResNet-50 | EfficientNet-B0 |
| --- | ---: | ---: |
| Top-1 on the 78-photo comparison | 66/78 (84.6%) | 69/78 (88.5%) |
| Macro-F1 | 0.8244 | 0.8721 |
| Top-5 on the 78-photo comparison | 78/78 | 78/78 |
| Top-1 on the earlier 136-photo comparison | 119/136 (87.5%) | 120/136 (88.2%) |
| Macro-F1 on the earlier comparison | 0.8810 | 0.8848 |
| Top-5 on the earlier comparison | 134/136 | 136/136 |
| White-throated Kingfisher correct | 16/18 | 18/18 |
| Indian Peafowl correct | 14/15 | 11/15 |
| Warm CPU forward pass, median | 13.0 ms | 88.2 ms |
| Cached Torchvision backbone download | 102.5 MB | 21.4 MB |

The benchmark used batch size one, four CPU threads and the same 24 prepared images, interleaved across models. The first timing run measured 13.0 ms and 88.4 ms, respectively. The model file sizes refer to cached official weights. The timings exclude preprocessing, Grad-CAM, model load and HTTP overhead.

Across the two archived batches, EfficientNet recognized 189 of 214 photos and ResNet recognized 185 of 214. Indian Peafowl performance fell on the 78-photo set, and both sets had already been used to compare ResNet checkpoints. With six classes, a top-five match excludes only the lowest-ranked class and offers little evidence of precise identification. Keep the current ResNet active in the demo, where its existing review threshold has separate evidence and its forward pass was faster on the project Mac. EfficientNet needs a checkpoint-specific review rule and new field evidence before deployment.

## Reproduce locally

Use the paths from the [kingfisher expansion run](phase-b-pilot.md#kingfisher-retraining-comparison) and retain its protected manifests. Add `--protect datasets/raw/inat-gate-known-v1/manifest.json --backbone efficientnet_b0` and choose a new run directory. Evaluate with `ml/evaluate_local.py` on `datasets/raw/inat-gate-known-v1/manifest.json` and `--review datasets/manifests/gate-known-v1-review.json`, excluding the original, expansion and reserved sets with repeated `--exclude-manifest` arguments.

```sh
.venv/bin/python ml/benchmark_pilot.py \
  datasets/raw/inat-gate-known-v1/manifest.json datasets/manifests/gate-known-v1-review.json \
  runs/six-species-expansion-v1/head.pt runs/efficientnet-b0-v1/head.pt
```

The raw evaluation, epoch history and both timing runs are in `runs/efficientnet-b0-v1/`. The baseline evaluation is in `runs/confidence-gate-v1/expanded-known.json`. The [official Torchvision checkpoint](https://docs.pytorch.org/vision/main/models/generated/torchvision.models.efficientnet_b0.html) was hash-verified on download.
