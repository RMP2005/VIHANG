# Phase B coverage audit and six-species pilot

## Photo availability

On 8 Dec 2026, iNaturalist listed at least 100 candidate observations for 19 of the 25 classes in India and three in Karnataka. Six India-wide classes fell short even before image review. Northern Lapwing had eight candidate observations and Forest Wagtail had 30. A viable 25-class corpus needs more independently sourced, reusable photos for these classes. The working target is 2,500–5,000 usable images across all 25, with roughly 100–200 per class to start.

Counts are research-grade, non-captive observations with photos under the CC0 or CC BY photo filter. They are upper bounds on candidate sightings, counted before inspecting media ownership, confirming labels and counting independent photographer groups. iNaturalist place IDs are `6681` for India and `7043` for Karnataka. Use `GET /v1/observations/species_counts` with `iconic_taxa=Aves`, `quality_grade=research`, `captive=false`, `photos=true`, `photo_license=CC0,CC-BY`, the relevant place and `per_page=500`. Northern Lapwing was checked separately via `GET /v1/observations` with `taxon_id=4857` and `per_page=0`. [iNaturalist API](https://www.inaturalist.org/api), [photo-license documentation](https://github.com/inaturalist/inaturalist-open-data).

| Original class | iNaturalist species | Taxon ID | India | Karnataka |
| --- | --- | ---: | ---: | ---: |
| Asian Green Bee-eater | *Merops orientalis* | 2229 | 930 | 111 |
| Brown-Headed Barbet | *Psilopogon zeylanicus* | 367535 | 53 | 3 |
| Cattle Egret | *Ardea coromanda* | 1585373 | 1,188 | 71 |
| Common Kingfisher | *Alcedo atthis* | 2599 | 514 | 32 |
| Common Myna | *Acridotheres tristis* | 204454 | 1,380 | 127 |
| Common Rosefinch | *Carpodacus erythrinus* | 9639 | 75 | 2 |
| Common Tailorbird | *Orthotomus sutorius* | 15347 | 438 | 51 |
| Coppersmith Barbet | *Psilopogon haemacephalus* | 367521 | 309 | 58 |
| Forest Wagtail | *Dendronanthus indicus* | 14146 | 30 | 2 |
| Gray Wagtail | *Motacilla cinerea* | 13688 | 214 | 28 |
| Hoopoe | *Upupa epops* | 20969 | 250 | 24 |
| House Crow | *Corvus splendens* | 8031 | 1,571 | 44 |
| Indian Grey Hornbill | *Ocyceros birostris* | 5540 | 195 | 38 |
| Indian Peacock | *Pavo cristatus* | 1204 | 1,268 | 169 |
| Indian Pitta | *Pitta brachyura* | 14388 | 75 | 18 |
| Indian Roller | *Coracias benghalensis* | 979665 | 373 | 36 |
| Jungle Babbler | *Argya striata* | 1289423 | 551 | 12 |
| Northern Lapwing | *Vanellus vanellus* | 4857 | 8 | 0 |
| Red-Wattled Lapwing | *Vanellus indicus* | 4871 | 984 | 74 |
| Ruddy Shelduck | *Tadorna ferruginea* | 7068 | 132 | 0 |
| Rufous Treepie | *Dendrocitta vagabunda* | 8305 | 505 | 21 |
| Sarus Crane | *Antigone antigone* | 508056 | 42 | 0 |
| White-Breasted Kingfisher | *Halcyon smyrnensis* | 204519 | 1,123 | 94 |
| White-Breasted Waterhen | *Amaurornis phoenicurus* | 199 | 436 | 34 |
| White Wagtail | *Motacilla alba* | 13695 | 161 | 0 |

Eastern Cattle-Egret is a provisional regional mapping of the original broad Cattle Egret label. Confirm the mapping during full dataset curation. White-throated Kingfisher is iNaturalist's display name for the bird listed as White-Breasted Kingfisher in the original release.

## Pilot design

The pilot selects the three planned hero birds, White-throated Kingfisher, Indian Roller and Common Myna. The additional kingfisher helps test confusion between similar local birds. Photo intake uses India-wide 240-pixel previews. It caps contributions at two photos per species per observer account or normalized photographer credit. It rejects identical files and likely repeat previews using a conservative difference-hash threshold, then flags ambiguous images for visual review before splitting. Each observer account and author credit stays within one partition, even when their photos cover different species. The check can miss aliases, edited images and unrecorded shared birding trips. The Bengaluru survey has a separate protocol and will be evaluated independently.

For a lightweight run, freeze an ImageNet-pretrained ResNet-50 and train only its final layer. The backbone reads basic visual patterns. The trained final layer learns how those patterns map to the six species labels. Preserve the full photo frame with normalized 224 × 224 padded inputs, and mirror only training photos. Use a roughly 70:15:15 split within each species and select the checkpoint using validation macro-F1 before scoring the previously unused test partition. A class-averaged score exposes failures on the smaller classes. [Torchvision ResNet-50 weights](https://docs.pytorch.org/vision/main/models/generated/torchvision.models.resnet50.html).

## Verified run

The intake saved 324 attributed photos (312 CC BY and 12 CC0), 54 per class. It rejected three additional downloaded candidates before review. Visual screening of all previews removed 60 files with detached feathers, dead specimens, an unrelated main subject or too little detail to see the bird. Difficult photos with a discernible bird stayed eligible. The resulting 264 photos represented 82 groups connected by shared observer account or normalized photographer credit. This workflow screens quality and provenance. It does not independently verify every species label against an ornithologist.

| Partition | Photos | Photographer groups |
| --- | ---: | ---: |
| Train | 184 | 58 |
| Validation | 39 | 12 |
| Test | 41 | 12 |

The split passed pairwise checks for shared photo IDs, observation IDs, observer accounts, photographer credits, group IDs and content hashes. The official Torchvision ResNet-50 ImageNet V2 checkpoint was verified by SHA-256. Apple MPS extracted features and the CPU trained a linear classification layer. The 184 training photos plus their mirrors produced 368 feature vectors. Validation selected epoch 7 out of 20. The notebook was executed against the saved metrics, and the standalone prediction script reloaded the saved classifier and correctly identified a held-out Common Kingfisher. [Torchvision checkpoint source](https://github.com/pytorch/vision/blob/main/torchvision/models/resnet.py).

## Results and observed failures

**36 of 41 held-out iNaturalist photos classified correctly (87.8% accuracy, 0.869 macro-F1).** This is an internal result for six species and 12 held-out photographer groups. No independent Bengaluru field photos were in this test.

| Species | Correct / tested | Recall |
| --- | ---: | ---: |
| Indian Peafowl | 6 / 6 | 100% |
| Asian Green Bee-eater | 7 / 7 | 100% |
| Common Kingfisher | 7 / 7 | 100% |
| Common Myna | 6 / 7 | 86% |
| White-throated Kingfisher | 3 / 7 | 43% |
| Indian Roller | 7 / 7 | 100% |

Four of the five errors were White-throated Kingfishers. Three were labeled Common Kingfisher and one Indian Roller. The confused examples include two clear views of the breast and bill, so the failures extend beyond distant subjects. The remaining error was a small Common Myna in a tree predicted as Asian Green Bee-eater with a raw score of 0.97. Raw scores can be high for wrong answers. This classifier always ranks its six classes. Add an independent set with look-alikes, unsupported species and non-birds before testing any confidence threshold.

Collect more independent photos of both kingfishers, especially side/front views with clear throat, bill and breast features, and distant field views. Reserve fresh photos for the next evaluation. The six-class test has already been inspected and should not set future thresholds or be presented as a fresh test after model tuning.

## Run files

- Verified inputs and attribution are in `datasets/raw/inat-india-pilot-v3/manifest.json`. The visual decisions are in `datasets/manifests/six-species-v1-review.json`.
- The local `runs/six-species-v1/` folder contains the split, classifier head, epoch-by-epoch losses, metrics, predictions and executed notebook.
- [Notebook](../notebooks/six_species_pilot.ipynb) reads these run outputs.
- [Intake](../ml/collect_pilot.py), [training](../ml/train_pilot.py) and [prediction](../ml/predict_pilot.py) are reusable entry points. The intake uses a live source and a fresh collection can yield a different manifest.

## Targeted kingfisher expansion

The first expansion collected 24 new photos of each kingfisher using the photo-level CC0/CC BY filter. Visual screening set aside 14, leaving 17 per species. The collector discarded an additional near-duplicate during intake. The expansion has no shared photo ID, observation ID, observer account, normalized photographer credit, content hash or preview difference hash within three bits of the original intake. The checks cover recorded identities and preview fingerprints. They can miss re-uploads with different credits and substantial edits.

The local manifest is `datasets/raw/inat-kingfisher-expansion-v1/manifest.json` and the exclusions are in `datasets/manifests/kingfisher-expansion-v1-review.json`. This batch is for training. Keep the original run as historical evidence and gather the [independent Bengaluru field set](field-validation.md) before evaluating a new model.

```sh
.venv/bin/python ml/collect_pilot.py datasets/raw/inat-kingfisher-next --taxon-id 2599 --taxon-id 204519 --photos-per-species 24 --exclude-manifest datasets/raw/inat-india-pilot-v3/manifest.json --exclude-manifest datasets/raw/inat-kingfisher-expansion-v1/manifest.json
```

## Larger independent six-species test

The next evaluation uses a single India-wide batch with a target of 30 photos per species. The same photo-level CC0/CC BY filter, contributor caps, visual review and duplicate checks apply. The collector and evaluator exclude the original pilot, kingfisher expansion and the separate Bengaluru sanity-check collections. This is an additional iNaturalist test of the saved six-species checkpoint. Bengaluru field validation has its own collection protocol.

```sh
.venv/bin/python ml/collect_pilot.py datasets/raw/inat-six-species-holdout-v2 --photos-per-species 30 --max-pages 15 --allow-shortfall --preview-cache datasets/raw/.inat-small-preview-cache --exclude-manifest datasets/raw/inat-india-pilot-v3/manifest.json --exclude-manifest datasets/raw/inat-kingfisher-expansion-v1/manifest.json --exclude-manifest datasets/raw/inat-bengaluru-smoke-v1/manifest.json
```

If a taxon runs short, report its actual count and keep the same acceptance rules. Visual review takes place before prediction. The per-species denominators and raw prediction scores are retained with the result.

The collector acquired 180 candidates. Screening excluded 44 previews, including a visually repeated shot. One evaluation run scored 136 photos from 64 contributor groups with the original checkpoint. It matched 112 reference labels (82.4% Top-1, 0.831 macro-F1). The earlier 36/41 score describes a different test sample.

| Species | Correct / tested |
| --- | ---: |
| Asian Green Bee-eater | 23 / 26 |
| Common Kingfisher | 20 / 25 |
| Common Myna | 20 / 22 |
| Indian Peafowl | 16 / 17 |
| Indian Roller | 17 / 22 |
| White-throated Kingfisher | 16 / 24 |

White-throated Kingfisher again had the most misses. Three were labeled Common Kingfisher and three Indian Roller. Preserve this batch as evaluation evidence. The local report is `runs/six-species-holdout-v2/predictions.json`.

## Kingfisher retraining comparison

Train a second classifier head with the same frozen backbone, seed, input transform, augmentation and epoch limit. Add the 34 reviewed photos only to training and use the original validation set to select the checkpoint. Protect the original test photos, the Bengaluru check and the larger 136-photo batch from training. Because the larger batch has already been examined, use it for a paired regression comparison and reserve a fresh set for a new field-performance claim.

```sh
.venv/bin/python ml/train_expansion.py runs/six-species-v1/split.json datasets/raw/inat-india-pilot-v3/manifest.json datasets/raw/inat-kingfisher-expansion-v1/manifest.json datasets/manifests/kingfisher-expansion-v1-review.json runs/six-species-expansion-v1 --protect datasets/raw/inat-six-species-holdout-v2/manifest.json --protect datasets/raw/inat-bengaluru-smoke-v1/manifest.json --device mps
```

| Measure on the same 136 photos | Original | Expanded |
| --- | ---: | ---: |
| Total correct | 112 | 119 |
| Top-1 accuracy | 82.4% | 87.5% |
| Macro-F1 | 0.831 | 0.881 |
| White-throated Kingfisher correct | 16 / 24 | 21 / 24 |
| Common Kingfisher correct | 20 / 25 | 21 / 25 |

The expanded head corrected eight earlier errors and introduced one new error. The evaluator verified that both runs used exactly the same photo IDs and reference labels. The expanded model is the better candidate on this comparison batch. Fresh Bengaluru sessions are still needed to assess field generalization. The local outputs are `runs/six-species-expansion-v1/training.json`, `head.pt` and `regression.json`.
