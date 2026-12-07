# VIHANG

VIHANG (विहंग), “Intelligence for the wild,” is the product for BMSIT&M's BAIP508 Environmental Science project, “Deep Learning-Based Bird Species Recognition.” The academic demonstration is the first delivery priority. Use professional English in the repository, application and academic outputs. Explain new technical concepts in plain Hinglish using a specific example before introducing the technical term. Give candid feedback, lead with the largest risk, quote weak claims and ground criticism in evidence.

## Verified academic commitments

- Build a local South Indian bird recognition workflow with YOLOv8 per-bird localization, a pretrained ResNet-50 baseline, EfficientNet, ConvNeXt and ViT comparisons, calibrated confidence with manual review for unknowns, and Grad-CAM.
- Prepare a candidate 25-class manifest, provenance, rights, class counts, duplicate and corrupt-image QA and a reproducible 70:15:15 split by photographer, bird or session where identifiable. Preserve 224 × 224 normalized preprocessing and training-only augmentation. Keep the baseline notebook runnable and export documented run artifacts.
- Report Top-1, Top-5, macro-F1, precision and recall, per-class results, curves, confusion matrix and failure cases. Demo inference returns the top three alternatives. Measure detector mAP on annotated field photographs, and evaluate on a separate Bengaluru field survey. The 90%+ curated Top-1 figure is a target.
- Include site/date/time, a monitoring dashboard and an exportable report. Retain richness, Shannon, Simpson (1 − D), Pielou evenness and Chao1, with explicit sampling and count definitions. Link the evidence for SDG 15.5 and 13.3 to the academic report without overstating impact.
- The Zero Phase deck also names a 30+ local species ambition, while Phase 1 specifies a candidate 25-class scope. Keep those two claims visible and resolve any change with the project guide before describing final coverage.

## Architecture and evidence

Use a local Python 3.12 environment. Train and evaluate through reusable PyTorch/torchvision scripts and a thin Jupyter notebook. Prefer MPS once the required operations pass a small run, with CPU and documented Colab/CUDA options. Serve predictions, species references, reviewed sightings and surveys through FastAPI and SQLite. The proposed Next.js/TypeScript dashboard and independently loaded Three.js/R3F landing page are documented in [architecture](docs/architecture.md). Streamlit and Colab were named in the academic proposal. The web-stack deviation and training environment choice are recorded in [decisions](docs/decisions.md).

Plan for 2,500–5,000 usable photos for the 25-class baseline. Track class coverage, confirmed photo licenses and independent groups rather than filling the target with repeated photos. Keep the six-class pilot and its metrics clearly labeled as a smaller experiment. [Coverage audit](docs/phase-b-pilot.md)

Save run commands, seeds, dataset and split checksums, label mapping, transforms, model version and raw evaluation results. Never fabricate predictions, progress or metrics. Separate observed records, demo records and external range or conservation references. Count only reviewed data in biodiversity summaries. Store model weights, raw data, uploads and private locations locally outside Git. Attribute data, species facts and assets. Treat publisher labels and photo-level reuse rights as separate evidence.

## Design and Blender

Use a Western Ghats-inspired woodland edge with a water corridor and clearing. Build an actual Blender scene with three anatomically credible bird models and distinct animations. Indian Peafowl walks and moves its head and feathers, Common Kingfisher perches and takes off over water, Asian Green Bee-eater makes short aerial foraging flights. Work in Blender, record asset creator/URL/license, and export optimized GLB clips. Review motion from multiple angles and check it in the browser. Provide a static fallback and support reduced motion, touch and slower devices.

Use documentary-style editorial typography, warm ivory, forest greens, charcoal and restrained earthy accents. Use natural textures and intentional negative space. Keep the dashboard readable for faculty. Avoid generic SaaS layouts, purple-blue gradients, bento grids, glass panels, filler copy, icons and badges, excessive pills and rounding, fake metrics/testimonials and purposeless animation. Research references before production visual work and iterate from browser screenshots.

## Engineering and tests

Prioritize the upload-to-reviewed-observation flow. Share preprocessing and class configuration between training and serving. Keep code readable and dependencies small. Run the relevant checks for each change and record actual outcomes. Verify grouping and class balance, invalid and oversized uploads, no detection, uncertain and unsupported species, multi-bird crops, persistence, idempotent saves, sample-data isolation, all five indices and sparse cases. Exercise the integrated app locally and inspect desktop/mobile screenshots and the WebGL fallback before visual sign-off.

Review the open gaps in the progress tracker before starting a new phase. Resolve the gaps that affect the next deliverable and record what remains unverified. After a substantial, verified change, review the diff, create a focused Git commit and push it to the configured private GitHub upstream. Keep unrelated work, local samples and generated artifacts out of project commits.

## Current progress

Phase A established the academic commitments, public dataset provenance, the initial local environment and the implementation plan. Phase B now has a [six-species pilot](docs/phase-b-pilot.md) with a recorded split, evaluated model and executed notebook. The 25-species corpus and Bengaluru field evaluation are pending. Current checks and pending work live in [progress](docs/progress.md). Follow the [roadmap](docs/roadmap.md) and update the [decision log](docs/decisions.md) when changing scope, methodology or technology.
