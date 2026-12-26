"""Phase 3: Cleaning, Row-Shift Correction, and House-Rule Labels."""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(r"D:\Torodo\Task 3\torodo-ai-machine-learning-task-3")
OUT = ROOT / "AUDIT_PHASE_3"
OUT.mkdir(parents=True, exist_ok=True)

CLASSES = ["ok", "hole", "stain", "broken_end", "slub"]

df = pd.read_csv(ROOT / "annotations.csv", keep_default_na=False)

# 1. Verify 6 train-gold pixel duplicates
def sha256_img(path: Path) -> str:
    with Image.open(path) as im:
        return hashlib.sha256(np.asarray(im).tobytes()).hexdigest()

gold_hashes = {sha256_img(p): p.name for p in sorted((ROOT / "images" / "gold").glob("*.png"))}
train_gold_leaks = []
for p in sorted((ROOT / "images" / "train").glob("*.png")):
    h = sha256_img(p)
    if h in gold_hashes:
        train_gold_leaks.append({"image_id": p.stem, "file": p.name, "gold_match": gold_hashes[h], "sha256": h[:16], "reason": "Exact pixel match with gold set"})

leak_ids = {x["image_id"] for x in train_gold_leaks}

# 2. Verify 3 near-black images
near_black = []
for pid in ["patch_0016", "patch_0102", "patch_0158"]:
    arr = np.asarray(Image.open(ROOT / "images" / "train" / f"{pid}.png").convert("L"))
    near_black.append({
        "image_id": pid,
        "file": f"{pid}.png",
        "gold_match": "",
        "sha256": sha256_img(ROOT / "images" / "train" / f"{pid}.png")[:16],
        "reason": f"Unusable near-black frame (mean={arr.mean():.2f}, std={arr.std():.2f}, max={arr.max()})",
    })
unusable_ids = {x["image_id"] for x in near_black}

excluded_df = pd.DataFrame(train_gold_leaks + near_black)
excluded_df.to_csv(OUT / "EXCLUDED_TRAINING_IMAGES.csv", index=False)
excluded_ids = leak_ids | unusable_ids

# 3. Apply verified row-shift correction to Inspector A in Batches 7 & 8
# Visual verification proved C (tablet) is aligned and A (paper) is shifted +1: A_aligned[k] = A_orig[k+1]
df_corr = df.copy()
correction_rows = []
cleaning_log = []

for ex in train_gold_leaks + near_black:
    cleaning_log.append({"image_id": ex["image_id"], "action": "EXCLUDE_IMAGE", "rule": "HYGIENE_EXCLUSION", "reason": ex["reason"]})

for b in [7, 8]:
    a_idx = df_corr[(df_corr["batch"] == b) & (df_corr["inspector"] == "A")].sort_values("image_id").index.tolist()
    orig_imgs = df_corr.loc[a_idx, "image_id"].tolist()
    orig_lbls = df_corr.loc[a_idx, "label"].tolist()
    for k in range(len(a_idx)):
        new_lbl = orig_lbls[k + 1] if k + 1 < len(a_idx) else ""
        src_img = orig_imgs[k + 1] if k + 1 < len(a_idx) else "NONE_BOUNDARY"
        df_corr.loc[a_idx[k], "label"] = new_lbl
        correction_rows.append({
            "image_id": orig_imgs[k],
            "batch": b,
            "inspector": "A",
            "original_label": orig_lbls[k],
            "corrected_label": new_lbl,
            "source_image_id": src_img,
            "rule": "SHIFT_A_MINUS_1_IN_BATCH",
            "confidence": "Confirmed",
        })
        cleaning_log.append({
            "image_id": orig_imgs[k],
            "action": "SHIFT_LABEL_A",
            "rule": "SHIFT_A_MINUS_1_IN_BATCH",
            "reason": f"Batch {b} paper-entry offset: A[{orig_imgs[k]}] <- A_orig[{src_img}] ({orig_lbls[k]} -> {new_lbl})",
        })

pd.DataFrame(correction_rows).to_csv(OUT / "ANNOTATION_CORRECTIONS.csv", index=False)
pd.DataFrame(cleaning_log).to_csv(OUT / "CLEANING_LOG.csv", index=False)

# 4. Construct House-Rule Labels on eligible training images
house_rows = []
prov_rows = []
for img_id in sorted(df_corr["image_id"].unique()):
    sub = df_corr[df_corr["image_id"] == img_id]
    batch = int(sub["batch"].iloc[0])
    lbl_map = dict(zip(sub["inspector"], sub["label"]))
    valid = [lbl_map[k] for k in ("A", "B", "C") if k in lbl_map and lbl_map[k] in CLASSES]

    if img_id in excluded_ids:
        status = "EXCLUDED"
        hr_lbl = ""
        rule = "HYGIENE_EXCLUSION"
    elif len(valid) == 0:
        status = "NEEDS_ADJUDICATION"
        hr_lbl = ""
        rule = "MISSING_ALL"
    elif len(set(valid)) == 1 and len(valid) >= 2:
        status = "UNANIMOUS"
        hr_lbl = valid[0]
        rule = f"UNANIMOUS_{len(valid)}_OF_{len(valid)}"
    elif len(valid) == 3:
        c = Counter(valid).most_common()
        if c[0][1] == 2:
            status = "PROVISIONAL_MAJORITY"
            hr_lbl = c[0][0]
            rule = "MAJORITY_2_OF_3"
        else:
            status = "NEEDS_ADJUDICATION"
            hr_lbl = lbl_map.get("A", "")  # fallback for baseline only, flagged
            rule = "CONFLICT_3_WAY"
    elif len(valid) == 2:
        status = "NEEDS_ADJUDICATION"
        hr_lbl = lbl_map.get("A", valid[0])  # tie-break for baseline only, flagged
        rule = "CONFLICT_2_WAY"
    else:
        status = "NEEDS_ADJUDICATION"
        hr_lbl = valid[0]
        rule = "SINGLE_ANNOTATION"

    house_rows.append({
        "image_id": img_id,
        "batch": batch,
        "eligible": img_id not in excluded_ids,
        "A": lbl_map.get("A", "N/A"),
        "B": lbl_map.get("B", "N/A"),
        "C": lbl_map.get("C", "N/A"),
        "house_rule_label": hr_lbl,
        "decision_status": status,
        "rule": rule,
    })
    prov_rows.append({
        "image_id": img_id,
        "batch": batch,
        "eligible": img_id not in excluded_ids,
        "n_valid_annotations": len(valid),
        "rule": rule,
        "house_rule_label": hr_lbl,
    })

hr_df = pd.DataFrame(house_rows)
hr_df.to_csv(OUT / "HOUSE_RULE_LABELS.csv", index=False)
pd.DataFrame(prov_rows).to_csv(OUT / "LABEL_PROVENANCE.csv", index=False)

summary = {
    "total_images": 450,
    "excluded_images": len(excluded_ids),
    "eligible_images": int(hr_df["eligible"].sum()),
    "status_counts_eligible": hr_df[hr_df["eligible"]]["decision_status"].value_counts().to_dict(),
    "rule_counts_eligible": hr_df[hr_df["eligible"]]["rule"].value_counts().to_dict(),
}
with open(OUT / "phase3_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

print("PHASE 3 COMPLETE")
print(json.dumps(summary, indent=2))
