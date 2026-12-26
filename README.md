# LabelLens
### Evidence-Driven Annotation Quality Auditing for Computer Vision

A reproducible pipeline for measuring inter-annotator agreement, uncovering systematic labelling errors, auditing image integrity, and evaluating the effect of label correction on downstream model performance.

## Overview & Dataset
This project audits the Tantuvi Textiles synthetic fabric-patch dataset (**450** training images, **1,050** inspector annotations across **3** inspectors and **9** batches, and **120** isolated gold test images) across five classes: `ok`, `hole`, `stain`, `broken_end`, `slub`.

## Key Investigation Findings
- **Overall Agreement:** 308/450 unanimous (**68.44%**), 142/450 disagreements (**31.56%**).
- **Pairwise Cohen's $\kappa$:** `A vs B` = 0.7980 ($n=300$), `A vs C` = 0.5384 ($n=299$), `B vs C` = 0.7437 ($n=150$).
- **Verified Row-Shift (Batches 7–8):** Inspector A's `paper sheet, typed later` entries were displaced by +1 row relative to the image sequence, while Inspector C's `tablet` entries stayed aligned. Realigning A by `-1` row raised `A vs C` agreement from 24.00% $\rightarrow$ 91.84% (Batch 7) and 12.24% $\rightarrow$ 87.76% (Batch 8).
- **Data Hygiene:** Excluded **6** exact pixel-level train–gold duplicates and **3** near-black unusable frames (`patch_0016`, `patch_0102`, `patch_0158`).
- **Model-Assisted Review:** Reviewed 60 lowest-confidence OOF images (`RBF_SVM_PatchFeatures`). Final dispositions: **KEEP = 386**, **RELABEL = 47**, **REMOVE = 9**, **UNCERTAIN = 8** (`clean_labels.csv` = **433** images).

## Gold-Set Evaluation (`RBF_SVM_PatchFeatures`, $N = 120$)
| Label Strategy | Training Samples | Gold Accuracy | Gold Macro-F1 |
|---|---:|---:|---:|
| House Rule | 441 | 0.8833 | 0.8814 |
| Unanimous Only | 304 | 0.9083 | 0.9077 |
| Final Cleaned | 433 | **0.9167** | **0.9153** |

- **Cleaned vs. House Rule:** **+0.0339** macro-F1 (95% bootstrap CI `[+0.0081, +0.0710]`).
- **Cleaned vs. Unanimous Only:** **+0.0076** macro-F1 (95% bootstrap CI `[0.0000, +0.0267]`). This difference is small and its confidence interval touches zero on the 120-image gold set, so it should not be overstated.

## Notebooks & Reproduction
- **Executed Notebook:** [notebooks/label_quality_audit_executed.ipynb](notebooks/label_quality_audit_executed.ipynb)
- **Source Notebook:** [notebooks/label_quality_audit.ipynb](notebooks/label_quality_audit.ipynb)
- **Raw Data:** Excluded from this public repository; obtain the original Torodo Task 3 package independently and place `annotations.csv`, `gold_labels.csv`, and `images/` in the project root, then run `pytest` and `python INDEPENDENT_AUDIT/run_audit.py`.

## Limitations & Disclaimer
- Not a production-ready industrial inspection system.
- 8 uncertain images (`human_review/uncertain_images_review.csv`) and 20 blind validation images (`human_review/guide_validation_template.csv`) remain `PENDING HUMAN REVIEW`.
- *Synthetic dataset disclaimer: All data is synthetic and created for Torodo.*
