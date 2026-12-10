# Urban bird recognition and biodiversity profiles

Bengaluru is the field focus. This Observatory checkpoint expands the original six classes with House Crow, Rock Pigeon, House Sparrow, Black Kite and Rose-ringed Parakeet. These species are documented in regional checklists. Large-billed Crow remains available for manual identification. The 25-species academic comparison retains its original scope and split. [Bengaluru City Biodiversity Index](https://www.bengalurusustainabilityforum.org/wp-content/uploads/2024/09/City-Biodiversity-Index-Bangalore_26-August-2024.pdf) · [IISc Bangalore checklist](https://wgbis.ces.iisc.ac.in/envis/bngbirds.html) · [Bengaluru bird diversity assessment](https://threatenedtaxa.org/index.php/JoTT/article/view/8639)

## Data and test results

The frozen 11-class manifest has 1,019 reviewed photos, with 711 train, 151 validation and 157 test images. The partitions contain 168, 36 and 38 disjoint contributor groups. The run reuses the audited academic photos for the original six classes and House Crow. New India-wide iNaturalist intakes contribute to the four other classes. An international pigeon and sparrow supplement adds coverage after the first local and national intakes fell short. The collector retains the original taxon ID when verified subspecies and feral forms roll up into the species label. Only photo-level CC BY and CC0 previews were eligible. Technical and visual review screened out unusable photos, and the merger discarded two duplicates.

An ImageNet V2 ResNet-50 backbone extracted frozen features on MPS. The linear head trained on 224 × 224 images with training-only flips. On the grouped test set, 126 of 157 photos were correct at Top-1 (**80.3%**), Top-5 was **98.1%** and macro-F1 was **0.803**. These are checkpoint-specific test results.

| Added species | Reviewed photos | Grouped test Top-1 |
| --- | ---: | ---: |
| House Crow | 96 | 10/15 |
| Rock Pigeon | 109 | 15/17 |
| House Sparrow | 121 | 17/18 |
| Black Kite | 45 | 5/7 |
| Rose-ringed Parakeet | 39 | 5/6 |

On 99 separately reviewed archived photos, the new model ranked 80 correctly before the review gate. It ranked 68/78 correctly on the same six-species photo set where the original 6-class checkpoint ranked 66/78 correctly. House Crow was first on 12/21 older crow photos reserved from the original model’s unknown calibration batch. That batch never entered the new training or calibration. The new confidence gate marked 78/99 known photos as candidates, 70 of them correct. It also marked 2/6 unknown Rufous Treepies as candidates. Candidate wording and explicit human confirmation remain important.

The protected Bengaluru iNaturalist check had 13 reviewed in-scope photos and one Large-billed Crow. The model ranked 9/13 in-scope photos correctly. Those were House Crow (1/1), Rock Pigeon (1/1), Black Kite (4/7) and Rose-ringed Parakeet (3/4). There were no independently eligible Bengaluru House Sparrow photos in this batch. The Large-billed Crow was confidently confused with House Crow. The review interface points out the difference and offers a manual Large-billed Crow entry. City-scale field accuracy and robust rejection of unfamiliar birds remain open.

## Biodiversity in the application

Species profiles attach to **confirmed sightings** by taxon ID. They combine sourced range, habitat, ecological role and global conservation status with local field notes about what to observe. Counts come from the selected record type, and demo and field records remain separate. Range describes where a bird occurs. The site describes where the observer saw it.

A **timed survey** is a count of confirmed individuals at a place over a recorded period. For example, a 20-minute visit to a lake with two mynas and one kingfisher produces two species and three individuals. Repeat comparable visits to study changes in what was recorded. Chao1 is limited to eligible survey counts. A single sighting establishes one observation, and its species profile gives ecological context. Evidence of site-wide ecological change requires repeated effort and relevant habitat measurements.

## Reproduce locally

From the repository root, provide the named reviewed manifests and the visual approval JSON stored with each local intake. These snapshots are ignored by Git, as are trained checkpoints and raw results. The first urban intake and India top-up used iNaturalist place `6681`. The supplement used `--worldwide`, and the reserved Bengaluru intake used place `32239`. Photo-level rights and attribution travel with the manifests. Visual review passes only photographs with a recognizable live bird.

```sh
.venv/bin/python ml/build_observatory_manifest.py \
  datasets/raw/academic-reviewed-v1/manifest.json datasets/raw/observatory-urban-reviewed-v1 \
  --addition datasets/raw/observatory-urban-intake-v1/manifest.json datasets/raw/observatory-urban-intake-v1/review.json \
  --addition datasets/raw/observatory-urban-india-v2/manifest.json datasets/raw/observatory-urban-india-v2/review.json \
  --addition datasets/raw/observatory-urban-supplement-v1/manifest.json datasets/raw/observatory-urban-supplement-v1/review.json \
  --protect datasets/raw/observatory-bengaluru-v1/manifest.json \
  --protect datasets/raw/observatory-seven-known-v1/manifest.json \
  --protect datasets/raw/observatory-seven-calibration-v1/manifest.json \
  --protect datasets/raw/observatory-seven-unknown-v1/manifest.json \
  --protect datasets/raw/inat-bengaluru-smoke-v1/manifest.json

.venv/bin/python ml/train_pilot.py \
  datasets/raw/observatory-urban-reviewed-v1/manifest.json runs/observatory-urban-v1 --device mps

.venv/bin/python ml/confidence_gate.py \
  runs/observatory-urban-v1/head.pt datasets/raw/observatory-urban-reviewed-v1/manifest.json \
  runs/observatory-urban-v1/split.json \
  --unknown-calibration datasets/raw/observatory-seven-calibration-v1/manifest.json datasets/raw/observatory-seven-calibration-v1/review.json \
  --known-test datasets/raw/observatory-seven-known-v1/manifest.json datasets/raw/observatory-seven-known-v1/review.json \
  --unknown-test datasets/raw/observatory-seven-unknown-v1/manifest.json datasets/raw/observatory-seven-unknown-v1/review.json \
  --protect datasets/raw/inat-bengaluru-smoke-v1/manifest.json > runs/observatory-urban-v1/gate.json
```

The archived gate inputs reorganize previously reviewed photos. The 21 House Crow photos join the 78 originally known test photos. The new calibration uses two Common Tailorbirds and nine Red-wattled Lapwings. Two lapwing photos, IDs `49799176` and `17339125`, were excluded from calibration due to contributor overlap with the reserved evaluation and retained only in the technical provenance. The six Rufous Treepies remain a separate unknown test. The fitted temperature was 1.584893 and the threshold was 0.509054.

| Artifact | SHA-256 |
| --- | --- |
| Reviewed manifest | `cffcb1dd991b162866f6c7afaf673967417e13343d36aec1fae88daf323a0445` |
| Grouped split | `bcc8d8129d4b7efd55b4ed63e6f7dcc204309871933d49a64c96ada7b2a7a8e0` |
| Checkpoint | `e9ce6499ef9dd48c2551c1d2bfb57544208eba849ca4d26f0cfaa98fe27d93b3` |
| Review rule | `03e4305ff960dd25a7498377df4f5403433630a869254021783a60afd5ff2911` |
