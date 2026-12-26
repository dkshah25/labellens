# Reproducibility Report

- **Random seeds:** Fixed `SEED = 42` across all CV splits, model training, and bootstrap resampling.
- **Immutable raw data:** `annotations.csv`, `gold_labels.csv`, `images/train/`, and `images/gold/` were never modified.
- **Scripts:** `AUDIT_PHASE_1/phase1_analysis.py`, `AUDIT_PHASE_2/phase2_analysis.py`, `AUDIT_PHASE_3/phase3_analysis.py`, `AUDIT_PHASE_4/baseline_model.py`, `AUDIT_PHASE_5/phase5_review.py`, `AUDIT_PHASE_6/phase6_clean.py`, `AUDIT_PHASE_7/model_comparison.py`, and `INDEPENDENT_AUDIT/run_audit.py`.
