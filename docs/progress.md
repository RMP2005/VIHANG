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
| Phase B intake and training | Pending | Expand photo-level verified intake to sufficient independent groups across the candidate classes, audit image labels and near-duplicates, export the grouped split, then run the notebook and scripts. Original Kaggle photo rights remain unresolved. |
| Bengaluru field survey | Pending | Define observation protocol and annotations, collect independent sessions and document count review. Request the current academic deadline when scheduling with the guide. |
| Backend and frontend | Pending | No prediction service, database, or browser build yet. Begin once the first model bundle and survey data contract are defined. |
| Blender production | Pending | Verify asset reuse rights, model/rig three birds, build the setting, export clips and test in browser. |
| Phase 2 evidence | Pending | No trained weights, accuracy, curves, confusion matrices, real predictions or field results in the workspace. Generate these from recorded runs. |

The next measurable deliverable is a dated, rights-checked dataset manifest and a group-disjoint split inventory. The first compute checkpoint is a real small ResNet-50 training and inference run with a saved log.
