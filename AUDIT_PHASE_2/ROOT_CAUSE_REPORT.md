# Root Cause Report (Phase 2)

## Summary of Root Causes
1. **RC-01 (Confirmed): 1-Row Transcription Shift in Inspector A's Paper Entries (Batches 7–8).**
   - Inspector A's `paper sheet, typed later` records in Batches 7 and 8 are shifted by 1 row relative to the image sequence, while Inspector C's `tablet` records are correctly aligned.
2. **RC-02 (Confirmed): Train–Gold Pixel Leakage (6 images).**
   - 6 training images (`patch_0049`, `patch_0145`, `patch_0146`, `patch_0261`, `patch_0285`, `patch_0446`) are pixel-identical to 6 gold images.
3. **RC-03 (Confirmed): Near-Black / Unusable Frames (3 images).**
   - `patch_0016`, `patch_0102`, `patch_0158` have mean intensity ~4.0 and std ~2.6.
4. **RC-04 (Confirmed): Missing Annotation (1 record).**
   - Inspector A's label for `patch_0398` (or shifted `patch_0397`) in Batch 8 is empty (`""`).
5. **RC-05 (Strongly Supported): Faint `ok` vs `stain` Boundary Ambiguity.**
   - Largest source of non-shift disagreements (28/142), driven by subtle shading vs. lighting gradients.
