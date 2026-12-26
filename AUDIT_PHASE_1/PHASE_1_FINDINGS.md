# Phase 1 Findings

## Key Verified Findings
1. **Severe Batch-Specific Collapse in Batches 7 and 8:**
   - Unanimous agreement is 72%–92% in Batches 1–6 and 90% in Batch 9, but drops to **24.00%** (12/50, $\kappa = -0.0320$) in Batch 7 and **12.00%** (6/50, $\kappa = -0.1184$) in Batch 8.
2. **Entry Method Concentration:**
   - `tablet_only` images ($n=300$) have **81.67%** unanimous agreement (245/300).
   - `contains_paper_entry` images ($n=150$, Batches 3, 7, 8) have **42.00%** unanimous agreement (63/150).
   - However, Batch 3 (also paper-entered) has **90.00%** unanimous agreement (45/50), showing that paper entry alone does not automatically cause disagreement.
3. **Row-Shift Evidence in Batches 7 and 8:**
   - Testing a 1-row backward shift of Inspector C's labels within batch boundaries (`A[k]` vs `C[k+1]`) increases `A vs C` agreement from:
     - **Batch 7:** 24.00% (12/50) $\rightarrow$ **91.84%** (45/49), vs. 26.56% random permutation baseline.
     - **Batch 8:** 12.24% (6/49) $\rightarrow$ **87.50%** (42/48), vs. 21.29% random permutation baseline.
   - No other batch or inspector pair shows improvement under $\pm 1$ row shifts.
   - **Interpretation:** This is strong statistical evidence consistent with a 1-row misalignment during manual transcription of paper sheets in Batches 7 and 8. Visual verification against the images is still required in Phase 2 before applying any correction.
4. **Class Confusion:**
   - Outside Batches 7–8, `ok | stain` is the single largest disagreement pair (28 of 142 disagreements, 19.72%), suggesting boundary ambiguity on faint stains.

## Unresolved Questions for Phase 2
- Visual inspection of `DIFFICULT_IMAGES.csv` and Batches 7–8 to confirm whether Inspector A or Inspector C is aligned with the actual image content.
- Handling of the 1 missing label (Inspector A, Batch 8), the 3 near-black images, and the 6 train–gold pixel duplicates.
