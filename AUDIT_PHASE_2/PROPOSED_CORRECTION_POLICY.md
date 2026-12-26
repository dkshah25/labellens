# Proposed Correction Policy (Not Yet Applied)

1. **Deterministic Process Rules (Safe to Automate with Audit Log):**
   - **Remove Train–Gold Leaks:** Exclude the 6 training images with exact pixel matches to `images/gold/` (`patch_0049`, `patch_0145`, `patch_0146`, `patch_0261`, `patch_0285`, `patch_0446`).
   - **Re-align Batch 7 & Batch 8 Inspector A Labels:** Shift Inspector A's `paper sheet, typed later` labels backward by 1 row within each batch (`A_aligned[k] = A_orig[k+1]` for $k=0 \dots 48$), and mark `patch_0350` and `patch_0400` as missing A-label.
2. **Records Requiring Human Visual Review:**
   - **Near-black frames:** `patch_0016`, `patch_0102`, `patch_0158` (confirm unusable and remove).
   - **Remaining disagreements & model-flagged low-confidence patches:** Review at least the 60 lowest-confidence patches (including `ok` vs `stain` boundary cases and post-shift disagreements in Batches 7–8).
3. **Records Unchanged:**
   - All unanimous, non-leaked, valid-frame training patches remain unchanged.
4. **Auditability:**
   - Every change will be logged in `label_audit.csv` with `image_id`, `labels_given`, `house_rule_label`, `model_suggestion`, `model_confidence`, `final_label`, `action` (`kept`, `relabelled`, `removed`), and `reason`.
