# Six-species confidence and explanation experiment

## Boundaries

Use the expanded six-species checkpoint with its original preprocessing. Protect the original split, earlier photographed expansion and both prior evaluations. Collect fresh known-species photos, an unknown-species calibration set and a separate unknown-species test set. Require photographer, observation, photo ID and visual fingerprint separation across the collections. The resulting tests are India-wide iNaturalist evidence. Real Bengaluru field sessions, non-bird image testing, multi-bird detection and the full 25-class system remain separate work.

## Decision rule

Fit one temperature using cross-entropy loss on the existing 39-image known-species validation split. This split also selected the checkpoint. Use independent House Crow and Common Tailorbird photos to choose the score threshold. Among thresholds that accept at most 20% of those calibration unknowns, maximize known validation coverage. This calibration objective is a rule for selecting a threshold, not a guarantee on a different species. Test on new known photos plus Red-wattled Lapwing and Rufous Treepie. Report known coverage and rejected unknowns with counts. [Temperature scaling method](https://proceedings.mlr.press/v70/guo17a.html)

Grad-CAM uses gradients from the leading class score and activations from ResNet-50's final convolutional stage to highlight input regions that contributed to that score. Review a heatmap even when its highlighted background appears plausible. The map is coarse and provides no ground-truth bird box. [Grad-CAM paper](https://arxiv.org/abs/1610.02391)

## Reproduce locally

The three licensed photo intakes and their visual-review JSON files are stored outside Git. Each review contains the photo IDs screened in before inference.

```sh
mkdir -p runs/confidence-gate-v1
.venv/bin/python ml/confidence_gate.py runs/six-species-expansion-v1/head.pt datasets/raw/inat-india-pilot-v3/manifest.json runs/six-species-v1/split.json \
  --unknown-calibration datasets/raw/inat-gate-calibration-v1/manifest.json datasets/manifests/gate-calibration-v1-review.json \
  --known-test datasets/raw/inat-gate-known-v1/manifest.json datasets/manifests/gate-known-v1-review.json \
  --unknown-test datasets/raw/inat-gate-unknown-v1/manifest.json datasets/manifests/gate-unknown-v1-review.json \
  --protect datasets/raw/inat-kingfisher-expansion-v1/manifest.json \
  --protect datasets/raw/inat-six-species-holdout-v2/manifest.json \
  --protect datasets/raw/inat-bengaluru-smoke-v1/manifest.json > runs/confidence-gate-v1/gate.json
.venv/bin/python ml/explain_pilot.py runs/six-species-expansion-v1/head.pt runs/confidence-gate-v1/gate.json path/to/photo.jpg runs/confidence-gate-v1/overlay.png
```

## Fresh six-species check

The known-species intake acquired 92 previews. Visual review retained 78. The original checkpoint recognized 61 of 78 and the expanded checkpoint recognized 66 of the same 78 before applying any gate. White-throated Kingfisher improved from 10 of 18 to 16 of 18. Common Kingfisher and Indian Roller fell short of the 18-photo acquisition target after contributor exclusions. This selective iNaturalist batch helps confirm the direction of the earlier comparison and has limited per-species support.

## Gate and explanation results

| Measure | Calibration | Fresh test |
| --- | ---: | ---: |
| Known accepted | 20 / 39 | 38 / 78 |
| Correct among accepted known | 19 / 20 | 37 / 38 |
| Unknown accepted | 4 / 23 | 0 / 17 |

Temperature was 1.496 and the selected cutoff was 0.6933. Known validation log loss moved from 0.921 to 0.845. The test covered 11 Red-wattled Lapwings and six Rufous Treepies after review. The calibration set was imbalanced, with 21 House Crows and two Common Tailorbirds. Although all 17 test unknowns were sent for review, the sample is too small to establish reliable rejection across species. The rule also sent 40 of the 78 known photos for review, including 29 that the ungated classifier had labeled correctly. Treat this cutoff as an experimental review setting.

Executed the prediction and explanation command twice with the recorded gate. A Common Myna returned a candidate, and a Red-wattled Lapwing returned review with Common Myna as the leading provisional guess. Visual inspection found the first overlay on the myna and nearby perch. The rejected lapwing's overlay lit up background below the bird. That failure illustrates why a heatmap cannot confirm a species identification. The overlays, JSON decisions, fresh comparison and gate evaluation are stored locally under `runs/confidence-gate-v1/`.

Keep the classifier's six-species scope visible in the demo. Use independently collected Bengaluru photos, more unknown taxa and true non-bird scenes before turning the rule into a default.
