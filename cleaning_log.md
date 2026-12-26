# Phase 3 Cleaning Report

- **Total original training images:** 450
- **Excluded images:** 9
  - **6 train–gold pixel duplicates:** `patch_0049`, `patch_0145`, `patch_0146`, `patch_0261`, `patch_0285`, `patch_0446`
  - **3 near-black unusable frames:** `patch_0016`, `patch_0102`, `patch_0158` (mean ~4.0, std ~2.6, max=8)
- **Eligible training images:** 441
- **Row-shift correction applied:** Inspector A's `paper sheet, typed later` labels in Batches 7 and 8 were shifted by `-1` row within each batch (`A_aligned[k] = A_orig[k+1]`), leaving boundary images `patch_0350` and `patch_0400` without an A label.
- **House-rule status (441 eligible images):**
  - `UNANIMOUS`: 304 (193 2-of-2, 111 3-of-3)
  - `PROVISIONAL_MAJORITY`: 34 (2-of-3)
  - `NEEDS_ADJUDICATION`: 103 (98 2-way conflicts, 2 3-way conflicts, 3 single-annotation)
