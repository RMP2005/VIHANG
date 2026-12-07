# Project progress

Last updated 8 Dec 2026. Record completed items with a dated artifact or verification result.

| Item | State | Evidence or next step |
| --- | --- | --- |
| Local reference audit | Complete | Read and rendered both phase reviews and the work diary. [Discovery report](discovery.md) |
| Academic and architecture decisions | Complete for discovery | Scope differences and delivery choices recorded in the [decision log](decisions.md) and [architecture](architecture.md). Revised academic calendar remains unknown. |
| Dataset identity and metadata QA | Complete for discovery | Matched Kaggle v1, counted ZIP directory records, checked duplicate and class-name signals, and probed Karnataka iNaturalist counts. [Dataset notes](../datasets/README.md) |
| Python and Apple MPS | Smoke-verified | Created `.venv` with Python 3.12.14. CPU and direct MPS checks passed for tensors and an untrained ResNet-50 with synthetic input. |
| Blender and web tooling | Smoke-verified | Blender 5.2.3 direct headless GLB export passed. Live add-on is outdated and disconnected. Node 24 LTS available in the bundled runtime. |
| Workspace hygiene | Complete for discovery | Local Git initialized, ignore rules verified and project folders prepared. No initial commit. |
| Phase B intake and training | Pending | Acquire photo-level verified pilot data, check coverage and labels, export grouped split, then run the notebook and scripts. Original Kaggle photo rights remain unresolved. |
| Bengaluru field survey | Pending | Define observation protocol and annotations, collect independent sessions and document count review. Request the current academic deadline when scheduling with the guide. |
| Backend and frontend | Pending | No prediction service, database, or browser build yet. Begin once the first model bundle and survey data contract are defined. |
| Blender production | Pending | Verify asset reuse rights, model/rig three birds, build the setting, export clips and test in browser. |
| Phase 2 evidence | Pending | No trained weights, accuracy, curves, confusion matrices, real predictions or field results in the workspace. Generate these from recorded runs. |

The next measurable deliverable is a dated, rights-checked dataset manifest and a group-disjoint split inventory. The first compute checkpoint is a real small ResNet-50 training and inference run with a saved log.
