# Visual Review Report (Phase 5)

- **Scope:** 60 lowest-confidence training images selected from 5-fold stratified OOF predictions (`AUDIT_PHASE_4/uncertain_images.csv`).
- **Contact sheet:** `AUDIT_PHASE_5/flagged_contact_sheet.png` (6×10 grid with `image_id`, inspector labels, house-rule label, model prediction, confidence, and batch).
- **Review type:** **Model-assisted automated review** (`MODEL_ASSISTED_REVIEW.csv`). A blind `HUMAN_REVIEW_TEMPLATE.csv` is provided for independent human confirmation.
- **Dispositions (60 flagged images):**
  - `RELABEL`: **47** (inspector conflict resolved by model-assisted check with $p \ge 0.60$)
  - `UNCERTAIN`: **8** (low confidence $p < 0.60$ and inspector conflict; not silently relabelled)
  - `KEEP`: **5** (unanimous inspector agreement retained)
