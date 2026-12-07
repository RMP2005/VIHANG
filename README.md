# VIHANG (विहंग)

Intelligence for the wild.

VIHANG is the local bird identification and biodiversity monitoring application planned for the BMSIT&M BAIP508 Environmental Science project, “Deep Learning-Based Bird Species Recognition.” The workspace currently contains Phase A discovery and setup.

## Project files

- [Discovery report](docs/discovery.md) records the original commitments, their evidence and hardware checks.
- [Dataset verification](datasets/README.md) identifies the original publisher, class coverage, count discrepancy and acquisition criteria.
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
