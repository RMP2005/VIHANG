# Decision log

All entries dated 8 Dec 2026. These decisions describe the current implementation proposal and evidence.

| Decision | Reason and verification |
| --- | --- |
| Keep the document's academic title and use VIHANG as the product brand. | The decks and diary refer to “Deep Learning-Based Bird Species Recognition.” The product adds a distinct interface, species content and local observation history. |
| Keep YOLOv8, Grad-CAM, unfamiliar-species rejection, five indices, all three comparison families and a Bengaluru survey in the academic scope. | Both reviews support the full workflow. Start with the ResNet classifier and integrate a small pretrained detector before judging field readiness. |
| Use a rights-verified iNaturalist pilot while the Kaggle image rights remain unresolved. | Both the Kaggle title and data scope are verified. The rights field and credited Macaulay source leave an unanswered provenance question. The archive also shows likely split leakage and unresolved filename/folder label conflicts. Filtered iNaturalist is already named in the proposal. Preserve the Kaggle rows as candidates and record the source in any reported run. |
| Preserve the 70:15:15 target with source grouping and keep Bengaluru field data independent. | Shared photographers, birds, sessions and duplicate groups can inflate apparent generalization. The Kaggle provider supplied 80:20. Publish group balance and achieved ratios after QA. |
| Use native arm64 Python 3.12 and local MPS for the pilot. | PyTorch 2.15.0 and torchvision 0.29.2 passed a synthetic MPS tensor and ResNet-50 smoke check with direct Metal access. Limit the first run to a frozen head, then measure need for Colab or CPU paths. |
| Propose Next.js and FastAPI with SQLite in place of the original Streamlit UI. | Streamlit was a proposed implementation stack. The new structure supports a dedicated dashboard and Blender-driven public route while retaining local operation. The framework change belongs in the guide handoff and academic report. Colab remains an available training option. |
| Keep sightings and survey evaluation separate. | Photo-derived max-per-frame counts are a conservative survey proxy. Opportune uploads cannot support Chao1 or a claim about site-wide abundance. Show input, effort and denominator with each ecological measure. |
| Keep the three named Blender birds and make the hero a habitat mosaic with a water corridor and clearing. | All three names appear in the candidate dataset. Preserve species-specific movement and habitat cues and validate the images and animations during Phase D. |
| Preserve the supplied `refrences/` directory name and keep originals local. | This retains existing paths while keeping student identifiers and internal review artifacts out of Git. |
