# Final Project Report — Task 3: Label Quality Audit and Clean-Up

This project audited 450 training patches (1,050 annotations from Inspectors A, B, C across 9 batches) and evaluated three label strategies on an isolated 120-image gold set.

- **Confirmed root causes:** (1) 1-row transcription shift in Inspector A's paper entries for Batches 7–8; (2) 6 train–gold pixel duplicates; (3) 3 near-black unusable frames; (4) 1 missing annotation; (5) `ok` vs `stain` boundary ambiguity.
- **Final cleaned dataset:** 433 clean training images (`KEEP`: 386, `RELABEL`: 47, `REMOVE`: 9, `UNCERTAIN`: 8).
- **Gold-set results (`RBF_SVM_PatchFeatures`):** `A_HOUSE_RULE` = 0.8814 macro-F1, `B_UNANIMOUS_ONLY` = 0.9077 macro-F1, `C_FINAL_CLEANED` = 0.9153 macro-F1.
