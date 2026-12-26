# Publication Audit (`dkshah25/labellens`)

- **Dataset redistribution decision:** Raw Torodo dataset files (`annotations.csv`, `gold_labels.csv`, `images/`, `*.zip`) are excluded via `.gitignore` because explicit public redistribution permission is not granted.
- **Notebook execution:** `notebooks/label_quality_audit_executed.ipynb` executed cleanly in a fresh Python process with all outputs embedded.
- **Unit tests:** `pytest` (`tests/test_audit_integrity.py`) passed (3/3).
- **Independent audit:** `INDEPENDENT_AUDIT/run_audit.py` — 8 PASS, 0 FAIL, 1 PENDING HUMAN REVIEW (`GUIDE_VALIDATION_20.csv`).
- **Remaining human actions:** Independent human review of `human_review/uncertain_images_review.csv` (8 images) and `human_review/guide_validation_template.csv` (20 images).
