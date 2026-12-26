# Visual Ambiguity Report

Visual inspection of `ambiguity_contact_sheet.png` (tablet-only disagreements in Batches 1–6, 9) shows:
1. **`ok` vs `stain`** (`patch_0005`, `patch_0027`): Very faint shading variations without clear edges. Under the labelling guide, gentle lighting gradients are `ok`, while faint stains count as `stain`—creating a subjective threshold.
2. **`hole` vs `broken_end`** (`patch_0203`, `patch_0222`): `patch_0203` shows a dark circular `hole` (A=hole, C=hole, B=broken_end); `patch_0222` shows a vertical `broken_end` (A=broken_end, C=broken_end, B=hole). These are visually distinct, suggesting occasional individual misclicks rather than class-definition ambiguity.
3. **`stain` vs `slub`** (`patch_0171`, `patch_0256`): Both show clear bright horizontal `slub` streaks (A=slub, C=slub, B=stain).
4. **`broken_end` vs `slub`** (`patch_0006`, `patch_0008`): Both show bright horizontal `slub` streaks; `broken_end` is dark and vertical, so these are likely orientation/entry slips.
5. **`ok` vs `broken_end`** (`patch_0004`, `patch_0183`): Very faint or absent vertical line; borderline visibility.
