# Agreement Report (Phase 1)

## 1. Overall Image-Level Agreement (N = 450 images)
- **Unanimous:** 308 / 450 (**68.44%**)
- **Disagreement:** 142 / 450 (**31.56%**)
- *Note:* 300 images (Batches 1–3, 7–9) were annotated by 2 inspectors; 150 images (Batches 4–6) were annotated by 3 inspectors. Missing inspector records (`N/A`) are excluded from disagreement counts.

## 2. Pairwise Agreement & Cohen's Kappa
Raw percentage agreement measures observed exact matches, whereas **Cohen's kappa ($\kappa$)** adjusts for agreement expected by chance given each inspector's marginal label distribution.

| Pair | Overlapping Images ($n$) | Exact Matches | Raw Agreement (%) | Cohen's $\kappa$ |
| --- | ---: | ---: | ---: | ---: |
| `A vs B` | 300 | 255 | 85.00% | 0.7980 |
| `A vs C` | 299 | 194 | 64.88% | 0.5384 |
| `B vs C` | 150 | 121 | 80.67% | 0.7437 |

*Limitation:* `A vs B` covers Batches 1–6, `A vs C` covers Batches 4–9 (minus 1 missing label in Batch 8), and `B vs C` covers Batches 4–6 only. Direct comparison across pairs must account for these different batch populations.

## 3. Batch-Level Agreement
| Batch | $n$ | Unanimous | Disagreement | Unanimous % | Paper Entry? | `A vs B` $\kappa$ | `A vs C` $\kappa$ | `B vs C` $\kappa$ |
| ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| 1 | 50 | 40 | 10 | 80.00% | No | 0.7284 | — | — |
| 2 | 50 | 46 | 4 | 92.00% | No | 0.8878 | — | — |
| 3 | 50 | 45 | 5 | 90.00% | Yes | 0.8499 | — | — |
| 4 | 50 | 38 | 12 | 76.00% | No | 0.7673 | 0.7884 | 0.7906 |
| 5 | 50 | 36 | 14 | 72.00% | No | 0.7542 | 0.8037 | 0.6279 |
| 6 | 50 | 40 | 10 | 80.00% | No | 0.7937 | 0.8952 | 0.7918 |
| 7 | 50 | 12 | 38 | **24.00%** | Yes | — | **-0.0320** | — |
| 8 | 50 | 6 | 44 | **12.00%** | Yes | — | **-0.1184** | — |
| 9 | 50 | 45 | 5 | 90.00% | No | — | 0.8697 | — |

## 4. Most Frequent Disagreement Combinations (N = 142)
1. `ok | stain`: 28 (19.72%)
2. `broken_end | ok`: 12 (8.45%)
3. `ok | slub`: 12 (8.45%)
4. `hole | ok`: 11 (7.75%)
5. `broken_end | stain`: 8 (5.63%)
6. `hole | slub`: 8 (5.63%)
