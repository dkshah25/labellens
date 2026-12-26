# Memo to the Quality Head, Tantuvi Textiles

**Subject:** Why our first fabric-patch model underperformed, and how to fix the labelling process

Our audit of 450 training patches (1,050 inspector records) found that **the labels—not the model—were the main bottleneck**.

**What went wrong:**
1. **Paper-sheet row shift (Batches 7–8):** Inspector A's paper-sheet entries were typed one row off relative to the image sequence, while Inspector C's tablet entries stayed aligned. This collapsed A–C agreement to 24% in Batch 7 and 12% in Batch 8 (rising to 92% and 88% once realigned).
2. **Data hygiene issues:** 6 training patches were exact pixel duplicates of gold-set test patches, and 3 were unusable near-black frames.
3. **Faint-stain ambiguity:** `ok` vs `stain` accounted for 20% of all disagreements.

**Impact on the model:**
Using the exact same model on the untouched 120-image gold set, cleaning raised macro-F1 from **0.8814** (raw house-rule labels) to **0.9153** (+0.0339, 95% CI `[0.0081, 0.0710]`), and slightly above unanimous-only labels (**0.9077**).

**Three process changes for Monday morning:**
1. **Retire paper-sheet transcription** at the inspection frame; use tablet entry with automatic `image_id` locking.
2. **Add an automated pre-training hygiene check** to reject blank/near-black frames and deduplicate against the gold test set.
3. **Update the one-page labelling guide** with clear `ok` vs `stain` boundary examples and require a quick second-inspector check on faint stains.
