# Project progress

Last updated 8 Dec 2026. Record completed items with a dated artifact or verification result.

| Item | State | Evidence or next step |
| --- | --- | --- |
| Local reference audit | Complete | Read and rendered both phase reviews and the work diary. [Discovery report](discovery.md) |
| Academic and architecture decisions | Complete for discovery | Scope differences and delivery choices recorded in the [decision log](decisions.md) and [architecture](architecture.md). Revised academic calendar remains unknown. |
| Dataset identity and metadata QA | Complete for discovery | Matched Kaggle v1, counted ZIP directory records, checked duplicate and class-name signals, and probed Karnataka iNaturalist counts. [Dataset notes](../datasets/README.md) |
| Licensed photo intake | Smoke-verified | Collected and inspected four photos per hero species with photo-level license, attribution and hashes. Flagged distant, blurred and low-light examples for review. [Sample details](../datasets/README.md#visual-qa-sample) |
| Python and Apple MPS | Smoke-verified | Created `.venv` with Python 3.12.14. CPU and direct MPS checks passed for tensors and an untrained ResNet-50 with synthetic input. |
| Blender and web tooling | Live | Blender 5.2.3 direct headless GLB export passed. Updated the MCP add-on to 2.2 (protocol 18) and reconnected it on loopback port 9876. Verified the open scene through MCP after the reload. Node 24 LTS is available in the bundled runtime. |
| Workspace hygiene | Verified | The initial discovery commit is on private GitHub `main` at `RMP2005/VIHANG`. Ignore rules cover local reference files, photo samples, environments, model weights and database files. |
| Phase B intake and training | Six-species pilot complete | Audited all 25 proposed classes and screened 324 licensed photo previews to retain 264. The grouped six-class test scored 36/41, with four mistakes on White-throated Kingfisher. Expand photo-level verified intake and collect new test data before retraining. Original Kaggle photo rights remain unresolved. [Run evidence](phase-b-pilot.md) |
| Kingfisher expansion | First batch screened | Collected 48 photos under CC BY or CC0 and retained 34 after visual screening, 17 per species. Verified no shared photo IDs, observations, observer IDs, photographer credits, file hashes or close preview fingerprints with the original intake. These are candidate training photos. [Expansion record](phase-b-pilot.md#targeted-kingfisher-expansion) |
| Larger six-species check | Verified | One batch of 180 candidates, 136 scored after screening, with 112 correct and 64 contributor groups. [Results](phase-b-pilot.md#larger-independent-six-species-test) |
| Kingfisher retraining | Compared | Added 34 screened photos to training and preserved the original validation set. On the same 136-photo comparison batch, the new checkpoint scored 119 correct versus 112 for the original. [Comparison](phase-b-pilot.md#kingfisher-retraining-comparison) |
| Fresh six-species and unknown check | Verified for pilot | The expanded model scored 66/78 fresh known photos, the review rule accepted 38/78 known and 0/17 unknown, and both Grad-CAM paths ran. [Results and limitations](confidence-gate.md) |
| Bengaluru field survey | Protocol drafted; local sanity check run | Screened two local iNaturalist photos against prior contributors and duplicates. The model identified the perched White-throated Kingfisher and missed the in-flight Common Kingfisher. Collect and annotate original independent sessions before treating the result as field validation. [Protocol and results](field-validation.md) |
| Backend and frontend | Pending | No prediction service, database, or browser build yet. Begin once the first model bundle and survey data contract are defined. |
| Blender production | Pending | Verify asset reuse rights, model/rig three birds, build the setting, export clips and test in browser. |
| Phase 2 evidence | Pilot recorded | The local first-run folder contains a trained head, loss history, confusion matrix, per-class results, saved predictions and an executed notebook. The 25-class run, model-family comparisons and external field results are pending. A six-species calibration and Grad-CAM experiment is recorded. |

The next measurable deliverable is broader rights-checked coverage, especially the six classes below 100 candidates and the species the model confused. Collect an independent Bengaluru field set before retraining or choosing any confidence threshold.
