# VIHANG (विहंग)

Intelligence for the wild.

VIHANG is the local bird identification and biodiversity monitoring application for the BMSIT&M BAIP508 Environmental Science project, “Deep Learning-Based Bird Species Recognition.” The browser demo uses a calibrated six-species classifier. The workspace also contains a separate 25-species grouped model comparison.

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

The dashboard uses the six-species expanded ResNet checkpoint and its matching [experimental review rule](docs/confidence-gate.md). Provide both local artifacts or reproduce them using the linked run instructions. In two terminals, from the repository root, run:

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

The photo journal summarizes records using richness, Shannon, Simpson (1 − D) and Pielou evenness where defined. For a timed survey, enter reviewed counts of individual birds, a site, date, local start time and duration. Add visible habitat conditions and a follow-up action if available. The downloadable report includes those notes, the limits of a single visit and links to UN targets 15.5 and 13.3. The survey adds Chao1 for nonempty standardized counts and stays in the selected demo or field record type.

Override local paths with `VIHANG_MODEL`, `VIHANG_GATE` or `VIHANG_DB`. Use `VIHANG_API_ORIGIN` in the frontend to change the loopback API origin. The local service also provides [interactive API documentation](http://127.0.0.1:8765/docs).
