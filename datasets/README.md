# Dataset verification

## Original Indian Birds dataset

The Zero Phase deck (slide 7) cites Indian-Birds with 25 species and about 37,000 images. The Bird-11K paper identifies it as Vaibhav Rokde (2023), and its authors link directly to Kaggle dataset `ichhadhari/indian-birds`. Phase 1 (slides 8 and 10) also allows candidate sources CUB-200-2011, NABirds or filtered iNaturalist. [Bird-11K Appendix D.1](https://aclanthology.org/2024.findings-naacl.131.pdf#page=22), [authors' source list](https://github.com/anguyen8/peeb/blob/main/Data_preparation.md#step-1-download-datasets).

| Publisher field verified 8 Dec 2026 | Value |
| --- | --- |
| Title and owner | Indian-Birds-Species-Image-Classification, Vaibhav Rokde |
| Dataset ID and version | `ichhadhari/indian-birds`, version 1 |
| Total uncompressed member size | 5,724,661,885 bytes (5.33 GiB) |
| Scope | 25 class directories, each with 1,200 train JPGs and 300 validation JPGs |
| Published total | 37,000 in the description, 37,500 by class count and the 30,000 + 7,500 train/validation split |
| Kaggle license field | CC0: Public Domain |
| Image source credited by uploader | eBird / Macaulay Library |

The publisher's ZIP index confirms 37,500 JPG entries, with 30,000 in `Birds_25/train` and 7,500 in `Birds_25/valid`. Archive entries count files. The final usable count depends on decoding, visual label review and deduplication. Kaggle's 80:20 split differs from the required grouped 70:15:15. [Kaggle dataset card](https://www.kaggle.com/datasets/ichhadhari/indian-birds), [Kaggle API metadata](https://www.kaggle.com/api/v1/datasets/view/ichhadhari/indian-birds).

### ZIP index findings

- **Likely duplicates:** 54 repeated pairs share a CRC32 and ZIP64 uncompressed size. Sixteen pairs cross the published train/validation boundary, accounting for 32 files. Confirm suspected duplicates by hashing the complete image bytes if the original photos become available for approved use. The index cannot detect similar photos or most altered copies.
- **Conflicting label cues:** All 1,500 filenames in `Asian-Green-Bee-Eater` use the `Brown-Headed-Barbet_<n>.jpg` pattern, and all 1,500 filenames in `Coppersmith-Barbet` use `Common-Tailorbird_<n>.jpg`. These are conflicts between the filename and folder label. A visual review is required to establish the actual species.
- **Audit method:** Read the last 65,557 bytes of the version 1 ZIP via HTTP Range, then read the 4,748,008-byte central directory at offset 5,683,283,534. Parse each file path, CRC32 and ZIP64 uncompressed length. Central directory SHA-256 `e51ecf52a14b36b42c49b940bdaab5bc056d2a13b91f9ca0647c4a34324d450c`. The check fetched directory metadata without acquiring the photos. [Version 1 archive endpoint](https://www.kaggle.com/api/v1/datasets/download/ichhadhari/indian-birds?datasetVersionNumber=1).

The uploader credits Macaulay Library. Cornell says photographers generally own the assets, and its research-media guidance describes requesting access. Verify the original rights or a research grant that covers the intended use before using the Kaggle photos for training or redistributing representative photos in the portfolio. The CC0 listing alone leaves the underlying rights unresolved. [eBird media FAQ](https://support.ebird.org/en/support/solutions/articles/48000960529), [Macaulay Library media use](https://support.ebird.org/en/support/solutions/articles/48001064551-requesting-and-downloading-media).

### Listed class labels

Asian Green Bee-eater, Brown-Headed Barbet, Cattle Egret, Common Kingfisher, Common Myna, Common Rosefinch, Common Tailorbird, Coppersmith Barbet, Forest Wagtail, Gray Wagtail, Hoopoe, House Crow, Indian Grey Hornbill, Indian Peacock, Indian Pitta, Indian Roller, Jungle Babbler, Northern Lapwing, Red-Wattled Lapwing, Ruddy Shelduck, Rufous Treepie, Sarus Crane, White-Breasted Kingfisher, White-Breasted Waterhen and White Wagtail. Keep all 25 as candidates for the data audit. Map original folder labels to a versioned taxonomic ID and scientific name after resolving synonyms, regional relevance and labels.

All three proposed Blender birds are on the listing. Look up the kingfisher by species ID so that Common Kingfisher (*Alcedo atthis*) and the separately listed White-Breasted Kingfisher remain distinct. Use the display name Indian Peafowl (*Pavo cristatus*) for the species labeled Indian Peacock, with a male character for the hero. The Asian Green Bee-eater is *Merops orientalis*. [Rokde's class listing](https://www.kaggle.com/datasets/ichhadhari/indian-birds), [India forest service field guide](https://library.ignfa.gov.in/wp-content/uploads/2026/03/POCKET-GUIDE-TO-THE-BIRDS-OF-THE-INDIAN-SUBCONTINENT-18617.pdf).

For the landing composition, stage the peafowl near the woodland edge, the kingfisher at fresh water and the bee-eater in an open clearing. Treat the scene as a Western Ghats-inspired setting. [Cornell peafowl life history](https://www.allaboutbirds.org/guide/Indian_Peafowl/lifehistory), [Kingfisher field guide](https://library.ignfa.gov.in/wp-content/uploads/2026/03/POCKET-GUIDE-TO-THE-BIRDS-OF-THE-INDIAN-SUBCONTINENT-18617.pdf#page=31), [Bee-eater field guide](https://library.ignfa.gov.in/wp-content/uploads/2026/03/POCKET-GUIDE-TO-THE-BIRDS-OF-THE-INDIAN-SUBCONTINENT-18617.pdf#page=32).

## Licensed candidate pilot

The [25-class source audit and six-species experiment](../docs/phase-b-pilot.md) record current India-wide coverage, visual screening and the first model evaluation.

Filtered iNaturalist is an original option. A public API metadata probe on 8 Dec 2026 used Karnataka (place ID `7043`), research-grade observations, with photos, and the `CC0,CC-BY` photo-license filter:

| Species | iNaturalist taxon ID | Matching observations |
| --- | --- | ---: |
| Indian Peafowl | 1204 | 169 |
| Common Kingfisher | 2599 | 32 |
| Asian Green Bee-eater | 2229 | 111 |

These API totals count observations before media-license verification, QA and grouping. One matching observation can have several photos with different terms. At face value, 15% of 32 Common Kingfisher observations is approximately five for a test split, before checking photographer and session groups. Pilot acquisition can broaden training geography within India if classes stay sparse, while keeping independent Bengaluru field photos for external validation. Record each photo's actual license and retain attribution. Photograph counts, independent group counts and post-QA coverage of all 25 classes are pending. [iNaturalist API](https://www.inaturalist.org/api), [Open Data provenance](https://github.com/inaturalist/inaturalist-open-data), [photo copyright guidance](https://help.inaturalist.org/en/support/solutions/articles/151000169918).

### Visual QA sample

On 8 Dec 2026, the intake script retrieved four Karnataka photos per hero taxon. The 12 photos come from 12 distinct observations and observer accounts. The manifest records 11 CC BY photos and one CC0 photo, with per-photo attribution, source URLs and hashes. All images decoded and their SHA-256 hashes were unique within this sample. A visual spot check found distant, dark and motion-blurred birds. Route those photos for crop or exclusion review before assigning training labels. Record them separately if retained for failure-case analysis.

The sample and manifest are stored locally in `datasets/raw/inat-karnataka-qa/`, outside Git. To repeat the probe, run `.venv/bin/python ml/inspect_pilot.py datasets/raw/inat-qa-new` from the workspace root with Python 3.12 and Pillow installed. The query uses live results, so a new run can select different observations. The sample establishes intake feasibility for three taxa. All-class coverage, image-level confirmation, near-duplicate checks and an independent test split are still pending. [Intake script](../ml/inspect_pilot.py)

CUB-200-2011 and NABirds are comparison or separately documented candidates. Check coverage and terms before any reuse. Do not blend same-species images into the baseline or the external test set without an explicit provenance and leakage audit. [Caltech CUB](https://www.vision.caltech.edu/datasets/cub_200_2011/), [Cornell NABirds terms](https://dl.allaboutbirds.org/merlin-computer-vision-terms-of-use).

## Data acceptance before full training

1. Register publisher, version, permitted usage and every available photo ID, original URL, photographer, observation/session ID, region, date, original label and taxonomic ID. Keep raw downloads unchanged and record hashes. Preserve raw and final class counts.
2. Verify image decoding and label quality. Group exact hashes and visually reviewed near-duplicates across sources. Record corrupt and rejected files and label conflicts. Trace burst photos and derivative/crop variants together.
3. Keep groups joined by shared photographer, individual bird, observation/session and duplicate evidence on one side of the seeded 70:15:15 split. Report achieved ratios and group balance. Mark missing metadata explicitly. Where grouping is impossible, report residual leakage risk and use independently collected field data to test generalization.
4. Freeze a separate Bengaluru field set with annotated bird counts, boxes and species, including truly unsupported birds, obscured birds, multi-bird frames and non-bird scenes. Keep an independent validation subset for threshold selection.
5. Preserve a source-specific split manifest and an independent external set. Publish metrics only alongside the applicable split and provenance report.
