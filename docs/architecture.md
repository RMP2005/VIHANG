# Proposed system architecture

The shortest demonstrable path is one real photo, real model output, a reviewed observation and live biodiversity calculations. A detector and multi-bird inputs extend the same path. Learning artifacts and the 3D scene have independent build processes.

```mermaid
flowchart LR
  Sources["Photo sources and local survey"] --> QA["QA and grouped split"]
  QA --> Train["PyTorch training and evaluation"]
  Train --> Bundle["Versioned model and evaluation artifacts"]
  Bundle --> API["FastAPI"]
  Web["Next.js observatory"] -->|Upload and review| API
  API --> Inference["YOLOv8 boxes, ResNet-50 candidates, confidence gate"]
  Inference --> Heatmap["Grad-CAM on a selected crop"]
  API --> DB[("SQLite sightings and surveys")]
  API --> Species["Sourced species accounts"]
  DB --> Reports["Biodiversity summaries and report"]
  Reports --> API
  Blender["Blender scene and animations"] --> GLB["GLB and still-image fallback"]
  GLB --> Landing["Three.js landing page"]
  Landing --> Web
```

## Training and serving

- Use Python 3.12, torchvision and PyTorch with a seeded 70:15:15 grouped split. Use the same label mapping, RGB conversion, orientation handling and normalized 224 × 224 preprocessing in train, validation and serving. Apply random transforms only to training images. Record each model's weight recipe and normalization where it differs.
- Freeze the ImageNet backbone, train the species head and record a small-device smoke run. Profile throughput and memory before fine-tuning the last stage. Compare EfficientNet-B0, ConvNeXt-Tiny and ViT-B/16 using the identical deduplicated split and clearly recorded training budgets. Start with frozen-backbone comparisons, then selectively fine-tune against validation metrics. Use local MPS when supported, CPU for inference or unsupported ops, and Colab/CUDA for longer comparisons if measured costs warrant it.
- Export a model bundle containing architecture, safe state dictionary, class-to-taxon map, preprocessing config, model and split hashes, training config and evaluation artifacts. Keep it independent of the notebook. Save Top-1, Top-5, macro precision, macro recall, macro-F1, per-class metrics, confusion matrices, train/validation curves, support and example failures.
- Start with a COCO-pretrained YOLOv8 nano bird detector. Validate recall and mAP@0.50 and mAP@0.50:0.95 on held-out human boxes and multi-bird frames. Treat detection misses, uncertain classifications and unsupported species as distinct conditions in evidence. Fine-tune only if measured misses justify obtaining more annotated data. Check the detector license before public distribution. [Ultralytics YOLOv8](https://docs.ultralytics.com/models/yolov8/).
- Calibrate classifier confidence on held-out known species, then choose an abstention threshold with separate known/unknown validation samples. Report unknown false acceptance, acceptance coverage and accuracy at observed coverage, plus no-bird and field-image behavior. Use an abstention state that offers manual review instead of turning a score into a confirmed identification.
- Serve up to three ranked candidates per bird crop. Compute Grad-CAM on the selected class's logit and a late convolutional layer, with gradients enabled. Map the coarse heatmap back to the image crop and use it to inspect attention and failure cases. [Grad-CAM paper](https://openaccess.thecvf.com/content_ICCV_2017/papers/Selvaraju_Grad-CAM_Visual_Explanations_ICCV_2017_paper.pdf).

## API and persistence

| Endpoint | Responsibility |
| --- | --- |
| `GET /api/health` | Service health and model-artifact readiness |
| `GET /api/model`, `GET /api/model/evaluation` | Model identity, classes, dataset, limitations and measured results when available |
| `POST /api/predictions` | Bounded image decoding, EXIF orientation correction, per-bird boxes and top three species with confidence and review status |
| `GET /api/predictions/{id}/grad-cam` | Retrieve or produce a heatmap keyed by prediction, crop, candidate and model version |
| `GET /api/species`, `GET /api/species/{id}` | Scientific/common names, habitat, range, roles, threats and conservation with claim-level citations |
| `POST /api/observations`, `GET /api/observations` | Idempotent save and reviewable history with optional observed date, time and site |
| `POST /api/surveys`, `GET /api/surveys/{id}` | Survey session, effort, submitted records and reviewed counts |
| `GET /api/biodiversity` | Count basis, filters, distributions, time series, index availability and report export |

Use stable taxonomy IDs and a local database. Keep the photo, the model's proposals, the human-confirmed species and individual count as separate data. Store the model ID with the prediction, and save the observation and its items atomically. Limit retained image data and avoid persisting GPS EXIF without explicit user input. Scope analytics by source, site and date. If model artifacts are absent, surface model readiness explicitly. Use empty analytics states and make sample data opt-in and labeled.

## Ecological methodology

For photo observations, show reviewed sighting records, trends and relative abundance within the selected records, with the denominator and count basis visible. For a declared Bengaluru survey, record site, date, start time, duration, effort, observers, known count limitations and completeness. Reconcile repeat frames within a session. Keep the original maximum-confirmed-individuals-in-one-frame rule as a conservative per-species session proxy when repeat photos would otherwise inflate counts. It can undercount birds seen in different frames. Treat field-reviewed protocol counts as a separate basis, and keep arbitrary per-image counts separate from both.

| Measure | Definition and display |
| --- | --- |
| Richness | Distinct species observed in the selected records or survey. Show 0 for an empty selection. |
| Shannon | H′ = −∑ pᵢ ln pᵢ, where pᵢ = nᵢ/N on the declared basis. Unavailable when N = 0. |
| Simpson | Display diversity 1 − ∑ pᵢ². Unavailable when N = 0. |
| Pielou | J′ = H′/ln S. Unavailable for S < 2. |
| Chao1 | With eligible standardized individual counts, use S + f₁²/(2f₂) when doubletons exist, with labeled bias-corrected fallback S + f₁(f₁ − 1)/(2(f₂ + 1)) when f₂ = 0. Mark unavailable for opportunistic uploads and photo proxies. |

Annotate effort or missing effort, observation count and data origin on trends, maps and reports. Show observation locations only where applicable and label external species range separately. Retrieve dated global assessments from IUCN/BirdLife and label India's conservation priority separately from global status. Cross-reference field guides for ecology, geographic range and species-specific threat evidence. Local indices describe a sample and cannot establish ecosystem health, change over time under unequal effort, or undiscovered species at a location. [State of India's Birds methodology](https://stateofindiasbirds.in/interpreting-soib-results/), [Chao1 documentation](https://cloud.r-project.org/web/packages/spacc/refman/spacc.html).

## Frontend and Blender

Use TypeScript and Next.js with a lightweight local API integration. Begin with upload, review, history and five-index reports. Use the same data payload for tables, charts and export. For the cinematic route, lazy-load a Blender-exported GLB scene or separate bird clips through React Three Fiber. Keep landing and observatory navigation usable without WebGL. Choose a forest-edge composition with water and an opening so the kingfisher and bee-eater's motion has habitat context. Use reduced motion and a still-image fallback, test GLB size and first contentful paint, and capture and inspect actual browser screenshots and recorded motion.
