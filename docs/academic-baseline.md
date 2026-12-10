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

## Reproduce

The raw manifests, visual decisions, copied previews, checkpoints and inference artifacts stay local. The training script starts from the official frozen ImageNet feature extractors and fits a linear head on MPS-extracted features. The image recipe remains padded and normalized 224 × 224 with training-only flips. The seed is 24 and validation macro-F1 selects the checkpoint.

- Inputs were `datasets/raw/inat-academic-v1`, `datasets/raw/inat-asia-supplement-v1`, `datasets/raw/commons-sarus-v1` and `datasets/raw/commons-sarus-topup-v1`.
- Run `ml/audit_intake.py --sheets` on each input, using the intended protected manifests and a fresh output directory. A visual review JSON names the manifest SHA-256 and maps inspected sheet stems, for example `508056-01`, to deferred photo IDs. The freeze step uses only inspected sheets.
- Run `ml/freeze_reviewed_intake.py` with one `--intake MANIFEST AUDIT REVIEW` entry per intake and the five reserved archives as repeated `--protect` arguments. By default it requires every proposed species to have at least 30 photos and three independent groups and verifies that a split can be constructed. `--subset-experiment` explicitly permits the separately labeled interim runs.
- Run `.venv/bin/python ml/train_pilot.py MANIFEST OUTPUT --backbone MODEL --device auto` to train. Use `resnet50`, `efficientnet_b0`, `convnext_tiny` or `vit_b_16`. Compare the frozen split checksum before interpreting any score differences.
