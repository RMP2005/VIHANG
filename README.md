# VIHANG (विहंग)

Intelligence for the wild.

VIHANG is a bird identification and biodiversity monitoring project for BMSIT&M's BAIP508 Environmental Science course. It is designed for recording sightings around Bengaluru. The live observatory suggests up to three species from a single photo, shows a heatmap when available and saves the identification after you confirm it.

## Try the demo

1. Open the [Bird Observatory](http://127.0.0.1:3000/observatory) and upload a clear photo of one bird. The urban checkpoint covers 11 species, including House Crow, Rock Pigeon and House Sparrow.
2. Review the suggestions and confirm the species before saving. The [Biodiversity overview](http://127.0.0.1:3000/observatory#journal) shows your saved species with reference information about their habitat, ecological role and conservation status.
3. Open [Timed bird surveys](http://127.0.0.1:3000/observatory#surveys) to record counts from a visit and export the report. Use demo records for practice. [Local setup](#run-the-local-observatory)

## Screenshots

| Interactive landing | Bird observatory |
| --- | --- |
| ![VIHANG landing with animated birds, a skyline and the Explore the model button](docs/screenshots/landing.webp) | ![Bird observatory with a Common Myna photo, model suggestions and a heatmap](docs/screenshots/observatory.webp) |

| Photo identification walkthrough | Biodiversity walkthrough |
| --- | --- |
| ![Left card stack explaining the photo identification process](docs/screenshots/identify.webp) | ![Right card stack explaining how confirmed bird counts become survey reports](docs/screenshots/biodiversity.webp) |

### Biodiversity dashboard

| Confirmed sightings and species profiles | Timed survey and downloadable report |
| --- | --- |
| ![Biodiversity overview with demo sighting totals and the House Crow profile](docs/screenshots/species-profile.webp) | ![Twenty-minute demo survey showing the birds counted and the downloadable report](docs/screenshots/timed-survey.webp) |

The biodiversity screenshots use demo records from an example lake.

The landing has three content screens. The two walkthroughs use scroll-driven depth, then open onto a clear sky with the flock still flying. Move a cursor through the sky to guide one bird while the others continue their routes. Reduced-motion and unsupported WebGL browsers get a still image and the same walkthrough content. [Flight assets and photo credits](docs/flight-landing.md) · [Observatory screenshot credit](docs/screenshots/credits.md)

## Models and why we used them

All four classifiers in the 25-species comparison started with ImageNet-pretrained backbones. The project froze each backbone, trained a small classification head and compared them on the same contributor-grouped split. The common 224 × 224 preprocessing and split keep the comparison consistent.

| Model | Why it is in the project | Where it runs |
| --- | --- | --- |
| **ResNet-50** | Residual connections help train deep networks. The pretrained convolutional backbone provides a conventional transfer-learning baseline and supports the live Grad-CAM workflow. | Calibrated 11-species Observatory and 25-species comparison |
| **EfficientNet-B0** | A compact convolutional baseline tests whether a smaller model can provide comparable results. | 25-species comparison |
| **ConvNeXt-Tiny** | A modern convolutional design tests whether an updated backbone can improve the same classification task. | 25-species comparison. Best held-out Top-1 at **80.0% (228/285)**, with **0.794** macro-F1 |
| **ViT-B/16** | A Vision Transformer processes an image as patches. It provides an attention-based comparison with the convolutional models. | 25-species comparison |
| **YOLOv8n** | The detector proposes boxes around birds so a classifier can evaluate individual crops. | Standalone localization experiment. Browser integration and annotated field detection metrics are pending |

Temperature scaling adjusts the live model’s confidence. A separate review threshold flags weak suggestions for manual checking. Grad-CAM highlights image regions that influenced the leading result. [Urban model evidence](docs/observatory-urban.md) · [Original six-species experiment](docs/confidence-gate.md) · [Detector probe](docs/detector-probe.md) · [25-species comparison](docs/academic-baseline.md)

## Dataset, scope and limitations

- **Bengaluru is the field focus.** The 11-species run uses 1,019 reviewed photos, including separate international pigeon and sparrow supplements. The held-out Bengaluru photo check is a small public-photo test. An independently collected and annotated field set is still pending.
- **Eleven species are available with the urban checkpoint.** House Crow, Rock Pigeon, House Sparrow, Black Kite and Rose-ringed Parakeet join Asian Green Bee-eater, Common Kingfisher, White-throated Kingfisher, Common Myna, Indian Peafowl and Indian Roller. Large-billed Crow has a manual record option. The academic comparison covers 25 candidate species with 1,842 reviewed photos. The academic target remains 2,500–5,000 usable, rights-checked photos.
- **The live model scored 80.3% Top-1 (126/157)** on its contributor-grouped test. The small Bengaluru public-photo check covered four supported species. [Urban evaluation](docs/observatory-urban.md)
- **The wider model is a research baseline.** Its best 80.0% was on the held-out academic split. The 90% goal remains a target. Wider confidence calibration and independent local validation are pending.

[Pilot and regional coverage](docs/phase-b-pilot.md) · [25-species dataset and results](docs/academic-baseline.md) · [Bengaluru field protocol](docs/field-validation.md)

## Environmental impact

The Biodiversity dashboard shows which species you confirmed and how often you recorded them. Sourced reference profiles explain their range, suitable habitat around Bengaluru, ecological role and conservation status. Timed surveys add counts of individuals, habitat observations and a suggested follow-up. For example, repeating a 20-minute count at the same lake lets a class compare observed richness and the relative counts across visits. The report explains the limits of a single visit and keeps demo records separate from field observations.

The dashboard and downloadable survey report cover richness, Shannon diversity, Simpson diversity (1 − D), Pielou evenness and Chao1 where the sampling data support them. These are monitoring and environmental education tools. The report connects them to biodiversity monitoring and climate education under UN targets 15.5 and 13.3. [Survey design](docs/architecture.md) · [UN goal 15](https://sdgs.un.org/goals/goal15) · [UN goal 13](https://sdgs.un.org/goals/goal13)

## Architecture

Next.js serves the landing and observatory. Blender supplies the animated bird model, and Three.js renders it on the landing. The observatory sends photos to a local FastAPI service for PyTorch inference. SQLite stores confirmed sightings and survey records. [Architecture and data flow](docs/architecture.md)

## Project files

- [Discovery report](docs/discovery.md) records the original commitments, their evidence and hardware checks.
- [Dataset verification](datasets/README.md) identifies the original publisher, class coverage, count discrepancy and acquisition criteria.
- [Six-species pilot report](docs/phase-b-pilot.md) records the India and Karnataka photo coverage and the first training experiment.
- [Model comparison](docs/model-comparison.md) records the overlapping evaluation sets, mistakes and local latency.
- [Grouped academic baseline](docs/academic-baseline.md) records the wider dataset and the fixed 25-species comparison.
- [Architecture](docs/architecture.md), [roadmap](docs/roadmap.md), [progress tracker](docs/progress.md) and [decision log](docs/decisions.md) describe implementation and remaining work.
- [Literature matrix](research/literature.md) connects the papers to choices and evaluation.
- [AGENTS.md](AGENTS.md) contains standing engineering and academic requirements.

## Local workspace

Use a native arm64 Python 3.12 interpreter and a project-local environment. Install the training dependencies in this environment. The runtime check uses tiny tensors and needs no model or image downloads.

```sh
uv venv --python 3.12 .venv
uv --no-cache pip install --python .venv/bin/python torch==2.15.0 torchvision==0.29.2
.venv/bin/python -c 'import torch, torchvision; print(torch.__version__, torchvision.__version__); print(torch.backends.mps.is_built(), torch.backends.mps.is_available()); device = "mps" if torch.backends.mps.is_available() else "cpu"; x = torch.ones(4, device=device, requires_grad=True); x.square().sum().backward(); print(device, x.grad.cpu().tolist())'
```

Raw datasets go in `datasets/raw/`, generated manifests in `datasets/manifests/` and weights in `models/`. The three source files are under the supplied spelling `refrences/`. Check [dataset verification](datasets/README.md) before acquiring the full archive. Academic references, raw media, local state, dependencies and weights are ignored by Git.

## Run the six-species pilot

The reviewed local dataset used for this report is in `datasets/raw/inat-india-pilot-v3/`. To repeat the training with that snapshot, use a new output directory.

```sh
.venv/bin/python ml/train_pilot.py datasets/raw/inat-india-pilot-v3/manifest.json runs/six-species-recheck --exclude datasets/manifests/six-species-v1-review.json
.venv/bin/python ml/predict_pilot.py runs/six-species-recheck/head.pt path/to/bird-photo.jpg
```

The first run uses Torchvision's ImageNet V2 ResNet-50 weights, cached under `models/torch-hub/`. For a fresh intake, run `.venv/bin/python ml/collect_pilot.py datasets/raw/inat-new-pilot --photos-per-species 54 --preview-cache datasets/raw/.inat-small-preview-cache`, review the downloaded previews and create an exclusion JSON with an `exclude_photo_ids` array for that collection. Live source results can change.

Open the [pilot notebook](notebooks/six_species_pilot.ipynb) with the project's Python kernel to walk through the recorded experiment in `runs/six-species-v1/`. Its kernel dependency is `ipykernel`. The notebook checks that real metrics exist before displaying any result.

## Run the local observatory

The dashboard loads the [11-species urban checkpoint and its matching review rule](docs/observatory-urban.md) when both are installed locally. It can also use the older [six-species checkpoint and review rule](docs/confidence-gate.md). The model’s species list reflects the checkpoint actually loaded. In two terminals, from the repository root, run:

```sh
uv pip install --python .venv/bin/python -r backend/requirements.txt
PYTHONPATH=ml .venv/bin/python -m uvicorn backend.app:app --host 127.0.0.1 --port 8765
```

```sh
cd frontend
npm ci
npm run dev
```

Open [the VIHANG flight landing](http://127.0.0.1:3000) and select **Explore the model**, or open [the observatory directly](http://127.0.0.1:3000/observatory). Use one photo of a visible bird at a time. The dashboard returns three candidates and a Grad-CAM overlay when the model produces one. Save a sighting only after selecting and confirming the species. Demo and field records have separate views. SQLite stores the confirmed records under `backend/data/` by default. Uploads are processed in memory.

Open [the habitat preview](http://127.0.0.1:3000/habitat) for the Blender woodland and optional 3D viewpoints. [Export instructions](docs/blender-blockout.md#browser-habitat-preview).

For a timed survey, enter reviewed counts of individual birds, a site, date, local start time and duration. Add visible habitat conditions and a follow-up action if available, then download the report from the same dashboard.

Override local paths with `VIHANG_MODEL`, `VIHANG_GATE` or `VIHANG_DB`. Use `VIHANG_API_ORIGIN` in the frontend to change the loopback API origin. The local service also provides [interactive API documentation](http://127.0.0.1:8765/docs).
