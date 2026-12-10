# Grouped academic baseline

The candidate scope contains 25 taxa. The India-only intake saved 2,200 technically eligible pictures. Visual screening deferred 507 previews and retained 1,693. A separately tracked Asia-wide intake targeted the 13 short classes with the same photo-level CC BY or CC0 filter, photographer cap and evaluation exclusions. All 867 saved previews passed technical checks. Targeted visual screening covered 169 supplemental photos for the five classes below the interim trainability threshold and retained 136. The other 698 supplemental photos remain candidates.

Wikimedia Commons contributed 13 visually screened Sarus Crane previews from nine photographers. Each manifest row retains its file page, credit, exact license and download URL. The combined Sarus Crane count is 31 photos from 22 connected contributor groups. The original region, cross-intake protections and source differences are recorded for each intake. This split includes Indian and Asian material and has no independently collected Bengaluru field data. [India intake audit](academic-intake.md), [Commons India category](https://commons.wikimedia.org/wiki/Category%3AAntigone_antigone_in_India), [Keoladeo category](https://commons.wikimedia.org/wiki/Category%3AAntigone_antigone_in_Keoladeo_National_Park).

The visual screen checked visible live birds, obvious artifacts, severe occlusion and unsuitable images. The retained labels use the original source taxonomy. Expert species verification and field evaluation remain pending. Eastern Cattle-Egret remains a provisional mapping.

## Interim results

| Experiment | Species | Train | Validation | Test | Top-1 | Top-5 | Macro-F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| India-only ResNet-50 | 20 | 1,131 | 239 | 253 | 78.7% | 95.3% | 0.790 |
| India plus targeted Asia supplement, ResNet-50 | 24 | 1,264 | 268 | 279 | 68.8% | 92.8% | 0.688 |

These snapshots used different class sets and photographer partitions. Their scores describe their own held-out sets. The twenty-class result cannot measure improvement over the 24-class experiment. In the 24-class result, Brown-headed Barbet and White Wagtail each had two correct predictions out of six. All partitions passed overlap checks for observer account, normalized author credit, photo, observation, file digest and connected photographer group.

## Fixed 25-species comparison

The 1,842-photo snapshot contains 1,283 training, 274 validation and 285 test images (69.7%, 14.9% and 15.5%). The partitions contain 154, 34 and 39 contributor groups. All four runs used the same split, with zero shared groups, observer accounts, photographer keys, observation IDs, photo IDs or file hashes between partitions. Combined preview fingerprint checks passed. Rebuilding the reviewed snapshot produced the same manifest and split preview byte for byte.

| Frozen backbone | Top-1 correct | Top-1 | Top-5 | Macro precision | Macro recall | Macro-F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ResNet-50 | 220 / 285 | 77.2% | 93.7% | 0.809 | 0.774 | 0.782 |
| EfficientNet-B0 | 204 / 285 | 71.6% | 93.3% | 0.748 | 0.691 | 0.704 |
| ConvNeXt-Tiny | 228 / 285 | 80.0% | 95.8% | 0.821 | 0.787 | 0.794 |
| ViT-B/16 | 211 / 285 | 74.0% | 92.3% | 0.763 | 0.718 | 0.715 |

ConvNeXt led the comparison by eight correct photos over ResNet. Another 29 correct predictions would be required to reach 90% on a test of this size. ConvNeXt identified 2 of 5 Forest Wagtails, 10 of 15 Common Kingfishers and 10 of 16 White-throated Kingfishers. The failure sheet includes a Forest Wagtail partly hidden by leaves, a small Common Kingfisher amid branches and a White-throated Kingfisher labeled Indian Roller. Sarus Crane was correct in all five test photos. That small sample gives limited evidence for the class. The strongest archived six-species model also led the 25-species comparison. [Six-species model comparison](model-comparison.md)

The live review threshold belongs to the earlier six-species checkpoint. The wider model requires its own calibration on new unsupported species and a separate annotated Bengaluru test. The recorded run folders are `runs/academic-reviewed-{resnet50,efficientnet_b0,convnext_tiny,vit_b_16}-v1`. They contain epoch curves, confusion matrices, per-class metrics and predictions. The ConvNeXt folder also contains the inspected failure sheet. Generate the figures with `ml/plot_baseline.py METRICS OUTPUT` using Matplotlib.

The snapshot SHA-256 is `4520c64cd0fff7cb45aa617521347e33d8095fae76910cab52f9bf97ecc19563`. The split SHA-256 is `9b2a321294a1a771895e17af7832c58b3a1dcec8f59f8785f38364e5b16ab32f`.

The closeout audit reopened 1,842 files and checked license fields, dimensions, checksums, fingerprints and the five protected manifests. All files passed. The snapshot contains 1,801 CC BY files and 41 CC0 files. The smallest class has 22 training photos, and the smallest test class has five photos. The frozen baseline can be used for the academic demonstration. The 2,500-photo target and unseen Bengaluru validation remain separate, open milestones. Closeout evidence is stored locally under `runs/academic-reviewed-final-audit/`.

## Reproduce

The raw manifests, visual decisions, copied previews, checkpoints and inference artifacts stay local. The training script starts from the official frozen ImageNet feature extractors and fits a linear head on MPS-extracted features. The image recipe remains padded and normalized 224 × 224 with training-only flips. The seed is 24 and validation macro-F1 selects the checkpoint.

- Inputs were `datasets/raw/inat-academic-v1`, `datasets/raw/inat-asia-supplement-v1`, `datasets/raw/commons-sarus-v1` and `datasets/raw/commons-sarus-topup-v1`.
- Run `ml/audit_intake.py --sheets` on each input, using the intended protected manifests and a fresh output directory. A visual review JSON names the manifest SHA-256 and maps inspected sheet stems, for example `508056-01`, to deferred photo IDs. The freeze step uses only inspected sheets.
- Run `ml/freeze_reviewed_intake.py` with one `--intake MANIFEST AUDIT REVIEW` entry per intake and the five reserved archives as repeated `--protect` arguments. By default it requires every proposed species to have at least 30 photos and three independent groups and verifies that a split can be constructed. `--subset-experiment` explicitly permits the separately labeled interim runs.
- Run `.venv/bin/python ml/train_pilot.py MANIFEST OUTPUT --backbone MODEL --device auto` to train. Use `resnet50`, `efficientnet_b0`, `convnext_tiny` or `vit_b_16`. Compare the frozen split checksum before interpreting any score differences.
