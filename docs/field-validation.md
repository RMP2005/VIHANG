# Bengaluru field validation

The first six-species result used held-out iNaturalist photos. A Bengaluru field test checks whether the classifier works on new photos taken during ordinary birding. Keep this collection private until the images, credits and any locations are ready to share.

## Collect and record

1. Pick safe, publicly accessible viewpoints around Bengaluru. Photograph birds from the path without approaching nests or disturbing them. Collect from multiple observers, sites and days.
2. Record a session ID, observer ID, coarse location, date, time, duration and whether the checklist is complete. In each session, retain the photo ID and photographer. Use original photos from the observers and record consent to use the images. Keep exact coordinates and metadata local.
3. Include both kingfishers wherever encountered. Keep head-on, side-on, distant and cluttered views. Also collect other supported species, unfamiliar birds and genuine non-bird scenes. Record what was actually encountered and keep rare or absent classes visible in the coverage report.
4. Label each visible bird with a box, species or unknown, and a review note. Have a second observer check labels if available. Mark disputed species as uncertain. Keep ambiguous examples for failure analysis and document whether they count toward the scored set.

## Keep the test independent

Assign a session and all burst photos, crops, edits and near-duplicates to one partition. Check for shared photographer IDs and existing photos before freezing the field test. Use separate sessions for threshold calibration. Keep the field test labels away from model selection. Count evaluable examples by class and group so a small class result can be interpreted with its denominator.

For biodiversity reporting, preserve observation counts and field effort separately from model predictions. When several photos show the same flock, record the maximum confirmed individuals visible together in a single frame as a conservative per-session proxy. Record complete checklists separately. [Project methodology](architecture.md)

## Status

### Bengaluru photo check

iNaturalist place `32239` (Bangalore, Karnataka) yielded 12 Common Kingfisher and 40 White-throated Kingfisher observations under the CC BY/CC0 photo filter. After excluding photo IDs, observations and contributors from both previous intakes, two Common Kingfisher observations and one White-throated Kingfisher observation remained before preview checks. [iNaturalist API](https://api.inaturalist.org/v2/docs/), [photo licensing](https://help.inaturalist.org/en/support/solutions/articles/151000169918).

Collected and visually reviewed one photo per species for a sanity check. The saved six-class model correctly identified the perched White-throated Kingfisher and labeled the small Common Kingfisher in flight as Asian Green Bee-eater. The latter expected label comes from the public observation. Both checked photos passed overlap checks against the pilot and expansion manifests. Two photos demonstrate individual outcomes and provide no useful accuracy estimate. The evaluated photos should be excluded from subsequent training collections.

The local batch and review are stored under `datasets/raw/inat-bengaluru-smoke-v1/` and `datasets/manifests/bengaluru-smoke-v1-review.json`. The saved predictions are in `runs/bengaluru-smoke-v1/predictions.json`. [Evaluation script](../ml/evaluate_local.py)

Original Bengaluru field sessions and annotations are pending. The iNaturalist checks do not carry the survey-effort data required for the ecology report.
