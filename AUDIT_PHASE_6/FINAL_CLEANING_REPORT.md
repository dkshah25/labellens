# Final Cleaning Report (Phase 6)

- **Total training images:** 450
- **Dispositions:**
  - `KEEP`: **386**
  - `RELABEL`: **47**
  - `REMOVE`: **9** (6 train–gold pixel duplicates, 3 near-black unusable frames)
  - `UNCERTAIN`: **8** (flagged for human review; excluded from `clean_labels.csv` rather than silently relabelled)
- **Final clean training set (`clean_labels.csv`):** **433** images (`ok`: 179, `stain`: 90, `hole`: 58, `slub`: 55, `broken_end`: 51).
