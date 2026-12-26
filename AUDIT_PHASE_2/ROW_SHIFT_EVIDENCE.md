# Row-Shift Evidence (Batches 7 and 8)

## 1. Metadata & Entry Sequence
In Batches 7 (`patch_0301`–`patch_0350`) and 8 (`patch_0351`–`patch_0400`):
- **Inspector A** used `paper sheet, typed later` (`2026-10-13` and `2026-10-14`).
- **Inspector C** used `tablet` (`2026-10-13` and `2026-10-14`).

## 2. Quantitative Alignment Tests
Comparing `A[k]` vs `C[k]` (original), `A[k]` vs `C[k+1]` (equivalent to shifting A backward by 1 row: `A_corrected[k] = A[k+1]`), and `A[k]` vs `C[k-1]`:

| Batch | Original `A[k] == C[k]` | Shifted `A[k] == C[k+1]` | Shifted `A[k] == C[k-1]` | Permutation Mean | Permutation $p$-value |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 7 ($n=50$) | 12/50 (24.00%) | **45/49 (91.84%)** | 13/49 (26.53%) | 13.18 | $< 0.0005$ |
| 8 ($n=49$) | 6/49 (12.24%) | **43/49 (87.76%)** | 9/48 (18.75%) | 10.60 | $< 0.0005$ |

## 3. Visual Verification (Decisive)
Statistical alignment alone cannot tell whether A or C is shifted. Visual inspection of `batch7_contact_sheet.png` and `batch8_contact_sheet.png` resolves this:
- `patch_0301`: Image shows a bright horizontal `slub`. **C = `slub`** (matches image); A = `stain` (matches `patch_0302`).
- `patch_0302`: Image shows a dark `stain`. **C = `stain`** (matches image); A = `ok`.
- `patch_0307`: Image shows a vertical `broken_end`. **C = `broken_end`** (matches image); A = `ok`.
- `patch_0314`: Image shows a dark `hole`. **C = `hole`** (matches image); A = `broken_end`.
- `patch_0352`: Image shows a vertical `broken_end`. **C = `broken_end`** (matches image); A = `hole` (matches `patch_0353`).
- `patch_0353`: Image shows a dark `hole`. **C = `hole`** (matches image); A = `slub`.

**Conclusion (Confirmed):** Inspector C (`tablet`) is aligned with the images. Inspector A's `paper sheet, typed later` entries in Batches 7 and 8 are displaced by 1 row (`A[k+1]` corresponds to image `k`, leaving `patch_0350` and `patch_0400` without a valid shifted A label).
