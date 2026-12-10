# Academic intake coverage

On 10 Dec 2026, the India-wide iNaturalist intake saved **2,200 candidates for the 25 proposed taxa**. A second pass reopened every file, checked SHA-256 and dimensions, and checked photo-level rights, attribution, duplicate fingerprints and overlap with the five protected evaluation or calibration manifests. All 2,200 saved files passed the technical audit. Of these, 2,152 were recorded as CC BY and 48 as CC0. The source collector rejected another seven likely duplicate previews and five unavailable or invalid previews.

The 2,200 technically eligible photos comprise 143 connected contributor groups. The largest group contains 48 photos. Per-species group counts overlap because contributors photograph multiple species. Thirteen classes had fewer than 100 candidates. Four had fewer than 30 and Northern Lapwing represented only two independent groups, which prevents an independent three-way split for that class. The cumulative shortfall across species below 100 is 611 candidates, before visual exclusions. The source includes 371 photos also present in the earlier pilot and kingfisher training intakes, so the totals must never be added together.

Contact sheets were generated for all 25 species. Screening reviewed all 2,200 previews and deferred 507, leaving 1,693. Five classes then fell below the operational minimum of 30 usable photos. The [grouped academic baseline](academic-baseline.md) records the additional Asia-wide iNaturalist screening and the Sarus Crane top-up from Wikimedia Commons. The independent Bengaluru field set remains pending.

| Candidate species | Eligible previews | Independent groups |
| --- | ---: | ---: |
| Indian Peafowl | 135 | 82 |
| Common Kingfisher | 118 | 71 |
| Asian Green Bee-eater | 135 | 80 |
| White-throated Kingfisher | 135 | 82 |
| Indian Roller | 111 | 65 |
| Common Myna | 135 | 84 |
| House Crow | 115 | 72 |
| Common Tailorbird | 98 | 60 |
| Red-wattled Lapwing | 135 | 85 |
| Rufous Treepie | 130 | 81 |
| Brown-headed Barbet | 26 | 17 |
| Eastern Cattle-Egret | 135 | 80 |
| Common Rosefinch | 43 | 28 |
| Coppersmith Barbet | 84 | 52 |
| Forest Wagtail | 16 | 13 |
| Gray Wagtail | 84 | 53 |
| Hoopoe | 87 | 58 |
| Indian Grey Hornbill | 90 | 55 |
| Indian Pitta | 38 | 27 |
| Jungle Babbler | 122 | 71 |
| Northern Lapwing | 4 | 2 |
| Ruddy Shelduck | 45 | 32 |
| Sarus Crane | 21 | 13 |
| White-breasted Waterhen | 105 | 66 |
| White Wagtail | 53 | 36 |

## Reproduce the audit

The manifest and review sheets stay local. Recorded manifest SHA-256 is `085598e17a343793cc58fb4b45bd7c35d61bbd111c83801b0b2ffb034c2dbd58`.

```sh
.venv/bin/python ml/collect_pilot.py datasets/raw/inat-academic-v1 \
  --academic-scope --photos-per-species 135 --max-pages 10 --allow-shortfall \
  --preview-cache datasets/raw/.inat-small-preview-cache \
  --exclude-manifest datasets/raw/inat-bengaluru-smoke-v1/manifest.json \
  --exclude-manifest datasets/raw/inat-six-species-holdout-v2/manifest.json \
  --exclude-manifest datasets/raw/inat-gate-known-v1/manifest.json \
  --exclude-manifest datasets/raw/inat-gate-unknown-v1/manifest.json \
  --exclude-manifest datasets/raw/inat-gate-calibration-v1/manifest.json
.venv/bin/python ml/audit_intake.py datasets/raw/inat-academic-v1/manifest.json runs/academic-intake-v1 \
  --sheets --protect datasets/raw/inat-bengaluru-smoke-v1/manifest.json \
  --protect datasets/raw/inat-six-species-holdout-v2/manifest.json \
  --protect datasets/raw/inat-gate-known-v1/manifest.json \
  --protect datasets/raw/inat-gate-unknown-v1/manifest.json \
  --protect datasets/raw/inat-gate-calibration-v1/manifest.json
```

The collector reads the live iNaturalist site, so a new collection can differ. Continue to record the geographic source, names and licenses for every new candidate. The Eastern Cattle-Egret mapping remains provisional. [Original coverage audit](phase-b-pilot.md#photo-availability), [iNaturalist API](https://www.inaturalist.org/api).
