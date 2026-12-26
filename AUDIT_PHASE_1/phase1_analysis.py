"""Phase 1: Label Quality Audit and Agreement Analysis.

Reproducible analysis of annotations.csv without touching original files
or using gold_labels.csv.
"""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score, confusion_matrix

ROOT = Path(r"D:\Torodo\Task 3\torodo-ai-machine-learning-task-3")
OUT = ROOT / "AUDIT_PHASE_1"
FIG = OUT / "figures"
OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

CLASSES = ["ok", "hole", "stain", "broken_end", "slub"]

# Load raw annotations
df = pd.read_csv(ROOT / "annotations.csv", keep_default_na=False)
assert len(df) == 1050, f"Expected 1050 rows, got {len(df)}"
assert df["image_id"].nunique() == 450, f"Expected 450 unique images, got {df['image_id'].nunique()}"

# ---------------------------------------------------------------------------
# 1A. Reconstruct Annotation Matrix
# ---------------------------------------------------------------------------
images = sorted(df["image_id"].unique())
matrix_rows = []
for img_id in images:
    sub = df[df["image_id"] == img_id]
    batches = sub["batch"].unique()
    assert len(batches) == 1, f"Multiple batches for {img_id}: {batches}"
    batch = int(batches[0])

    # Entry methods per inspector
    em_map = dict(zip(sub["inspector"], sub["entry_method"]))
    em_unique = sorted(set(sub["entry_method"]))
    entry_method = ";".join(f"{k}:{v}" for k, v in sorted(em_map.items()))

    lbl_map = dict(zip(sub["inspector"], sub["label"]))
    a_lbl = lbl_map.get("A", "")
    b_lbl = lbl_map.get("B", "")
    c_lbl = lbl_map.get("C", "")

    valid_lbls = [lbl_map[k] for k in ("A", "B", "C") if k in lbl_map and lbl_map[k] != ""]
    has_missing_label = any(k in lbl_map and lbl_map[k] == "" for k in ("A", "B", "C"))
    n_avail = len(valid_lbls)
    n_unique = len(set(valid_lbls))
    status = "unanimous" if n_unique == 1 and n_avail >= 2 else "disagreement"

    # Majority label (where determinable; if tie, not determinable without house rule, or note tie)
    counts = Counter(valid_lbls)
    most_common = counts.most_common()
    if len(most_common) == 1:
        majority = most_common[0][0]
    elif len(most_common) > 1 and most_common[0][1] > most_common[1][1]:
        majority = most_common[0][0]
    else:
        majority = "TIE"

    matrix_rows.append({
        "image_id": img_id,
        "batch": batch,
        "entry_method_summary": entry_method,
        "has_paper_entry": any(v == "paper sheet, typed later" for v in em_map.values()),
        "A": a_lbl if "A" in lbl_map else "N/A",
        "B": b_lbl if "B" in lbl_map else "N/A",
        "C": c_lbl if "C" in lbl_map else "N/A",
        "n_available": n_avail,
        "n_unique": n_unique,
        "status": status,
        "majority_label": majority,
        "missing_annotation": has_missing_label,
    })

mat = pd.DataFrame(matrix_rows)
mat.to_csv(OUT / "ANNOTATION_MATRIX.csv", index=False)

n_unanimous = int((mat["status"] == "unanimous").sum())
n_disagree = int((mat["status"] == "disagreement").sum())
assert n_unanimous + n_disagree == 450

# ---------------------------------------------------------------------------
# 1B. Label Distributions
# ---------------------------------------------------------------------------
dist_rows = []
# Overall
for lbl, cnt in df["label"].value_counts().items():
    dist_rows.append({"group_type": "overall", "group": "all", "label": lbl if lbl != "" else "<MISSING>", "count": int(cnt), "total": len(df), "pct": round(100 * cnt / len(df), 2)})
# By inspector
for insp, grp in df.groupby("inspector"):
    for lbl, cnt in grp["label"].value_counts().items():
        dist_rows.append({"group_type": "inspector", "group": insp, "label": lbl if lbl != "" else "<MISSING>", "count": int(cnt), "total": len(grp), "pct": round(100 * cnt / len(grp), 2)})
# By batch
for b, grp in df.groupby("batch"):
    for lbl, cnt in grp["label"].value_counts().items():
        dist_rows.append({"group_type": "batch", "group": str(b), "label": lbl if lbl != "" else "<MISSING>", "count": int(cnt), "total": len(grp), "pct": round(100 * cnt / len(grp), 2)})
# By entry_method
for em, grp in df.groupby("entry_method"):
    for lbl, cnt in grp["label"].value_counts().items():
        dist_rows.append({"group_type": "entry_method", "group": em, "label": lbl if lbl != "" else "<MISSING>", "count": int(cnt), "total": len(grp), "pct": round(100 * cnt / len(grp), 2)})
# By inspector x batch
for (insp, b), grp in df.groupby(["inspector", "batch"]):
    for lbl, cnt in grp["label"].value_counts().items():
        dist_rows.append({"group_type": "inspector_batch", "group": f"{insp}_B{b}", "label": lbl if lbl != "" else "<MISSING>", "count": int(cnt), "total": len(grp), "pct": round(100 * cnt / len(grp), 2)})

pd.DataFrame(dist_rows).to_csv(OUT / "LABEL_DISTRIBUTIONS.csv", index=False)

# Plot 1: Label distribution by inspector
fig, ax = plt.subplots(figsize=(8, 4.5))
ct_insp = pd.crosstab(df[df["label"] != ""]["inspector"], df[df["label"] != ""]["label"])[CLASSES]
ct_insp.plot(kind="bar", ax=ax)
ax.set_title("Label Distribution by Inspector")
ax.set_ylabel("Count")
ax.set_xlabel("Inspector")
plt.tight_layout()
plt.savefig(FIG / "label_dist_by_inspector.png", dpi=150)
plt.close()

# Plot 2: Label distribution by batch
fig, ax = plt.subplots(figsize=(10, 4.5))
ct_batch = pd.crosstab(df[df["label"] != ""]["batch"], df[df["label"] != ""]["label"])[CLASSES]
ct_batch.plot(kind="bar", stacked=True, ax=ax)
ax.set_title("Label Distribution by Batch")
ax.set_ylabel("Count")
ax.set_xlabel("Batch")
plt.tight_layout()
plt.savefig(FIG / "label_dist_by_batch.png", dpi=150)
plt.close()

# ---------------------------------------------------------------------------
# 1C. Agreement Metrics (Pairwise & Per-Batch)
# ---------------------------------------------------------------------------
def pairwise_stats(df_mat: pd.DataFrame, i1: str, i2: str):
    sub = df_mat[(df_mat[i1].isin(CLASSES)) & (df_mat[i2].isin(CLASSES))]
    n = len(sub)
    if n == 0:
        return None, None
    agree = int((sub[i1] == sub[i2]).sum())
    pct = round(100 * agree / n, 2)
    kappa = round(float(cohen_kappa_score(sub[i1], sub[i2], labels=CLASSES)), 4)
    return {"pair": f"{i1}_vs_{i2}", "n": n, "agree": agree, "pct_agree": pct, "cohen_kappa": kappa}, sub

pair_rows = []
conf_rows = []
for i1, i2 in [("A", "B"), ("A", "C"), ("B", "C")]:
    res, sub = pairwise_stats(mat, i1, i2)
    pair_rows.append(res)
    cm = confusion_matrix(sub[i1], sub[i2], labels=CLASSES)
    for r_i, c1 in enumerate(CLASSES):
        for c_i, c2 in enumerate(CLASSES):
            conf_rows.append({"pair": f"{i1}_vs_{i2}", "inspector1_label": c1, "inspector2_label": c2, "count": int(cm[r_i, c_i])})

pd.DataFrame(pair_rows).to_csv(OUT / "PAIRWISE_AGREEMENT.csv", index=False)
pd.DataFrame(conf_rows).to_csv(OUT / "PAIRWISE_CONFUSION_TABLES.csv", index=False)

# Batch-level agreement
batch_rows = []
for b, grp in mat.groupby("batch"):
    n_img = len(grp)
    n_unan = int((grp["status"] == "unanimous").sum())
    row = {
        "batch": int(b),
        "n_images": n_img,
        "unanimous": n_unan,
        "disagreement": n_img - n_unan,
        "pct_unanimous": round(100 * n_unan / n_img, 2),
        "has_paper_entry": bool(grp["has_paper_entry"].any()),
    }
    for i1, i2 in [("A", "B"), ("A", "C"), ("B", "C")]:
        res, _ = pairwise_stats(grp, i1, i2)
        if res:
            row[f"{i1}_{i2}_n"] = res["n"]
            row[f"{i1}_{i2}_pct"] = res["pct_agree"]
            row[f"{i1}_{i2}_kappa"] = res["cohen_kappa"]
        else:
            row[f"{i1}_{i2}_n"] = 0
            row[f"{i1}_{i2}_pct"] = None
            row[f"{i1}_{i2}_kappa"] = None
    batch_rows.append(row)

batch_df = pd.DataFrame(batch_rows)
batch_df.to_csv(OUT / "BATCH_AGREEMENT.csv", index=False)

# Plot 3: Batch unanimous agreement %
fig, ax = plt.subplots(figsize=(8, 4.5))
colors = ["#d95f02" if p else "#1b9e77" for p in batch_df["has_paper_entry"]]
ax.bar(batch_df["batch"].astype(str), batch_df["pct_unanimous"], color=colors)
ax.set_title("Unanimous Agreement % by Batch (Orange = Contains Paper-Entered Records)")
ax.set_ylabel("Unanimous Agreement (%)")
ax.set_xlabel("Batch")
ax.set_ylim(0, 100)
plt.tight_layout()
plt.savefig(FIG / "batch_unanimous_agreement.png", dpi=150)
plt.close()

# ---------------------------------------------------------------------------
# 1D. Entry Method Analysis
# ---------------------------------------------------------------------------
em_rows = []
for has_paper, grp in mat.groupby("has_paper_entry"):
    n = len(grp)
    unan = int((grp["status"] == "unanimous").sum())
    em_rows.append({
        "group": "contains_paper_entry" if has_paper else "tablet_only",
        "n_images": n,
        "unanimous": unan,
        "disagreement": n - unan,
        "pct_unanimous": round(100 * unan / n, 2),
    })
pd.DataFrame(em_rows).to_csv(OUT / "ENTRY_METHOD_ANALYSIS.csv", index=False)

# ---------------------------------------------------------------------------
# 1E. Row-Shift Investigation (within batch & inspector boundaries)
# ---------------------------------------------------------------------------
shift_rows = []
rng = np.random.default_rng(42)

for b in sorted(df["batch"].unique()):
    b_mat = mat[mat["batch"] == b].sort_values("image_id").reset_index(drop=True)
    # Determine active inspector pairs in this batch
    for i1, i2 in [("A", "B"), ("A", "C"), ("B", "C")]:
        sub = b_mat[(b_mat[i1].isin(CLASSES)) & (b_mat[i2].isin(CLASSES))]
        if len(sub) < 10:
            continue
        s1 = sub[i1].tolist()
        s2 = sub[i2].tolist()
        n = len(s1)
        orig_match = sum(x == y for x, y in zip(s1, s2))

        # Shift i2 forward by +1 (s2[k] compared with s1[k+1], i.e. n-1 overlapping)
        fwd_match = sum(s1[k + 1] == s2[k] for k in range(n - 1))
        # Shift i2 backward by -1 (s2[k+1] compared with s1[k], i.e. n-1 overlapping)
        bwd_match = sum(s1[k] == s2[k + 1] for k in range(n - 1))

        # Permutation baseline (1000 random shuffles of s2)
        perm_matches = [sum(x == y for x, y in zip(s1, rng.permutation(s2))) for _ in range(500)]
        perm_mean = float(np.mean(perm_matches))

        shift_rows.append({
            "batch": int(b),
            "pair": f"{i1}_vs_{i2}",
            "n_orig": n,
            "orig_matches": orig_match,
            "orig_pct": round(100 * orig_match / n, 2),
            "n_shifted": n - 1,
            "fwd_shift_i2_matches": fwd_match,
            "fwd_shift_pct": round(100 * fwd_match / (n - 1), 2),
            "bwd_shift_i2_matches": bwd_match,
            "bwd_shift_pct": round(100 * bwd_match / (n - 1), 2),
            "perm_baseline_matches": round(perm_mean, 2),
            "perm_baseline_pct": round(100 * perm_mean / n, 2),
        })

pd.DataFrame(shift_rows).to_csv(OUT / "ROW_SHIFT_INVESTIGATION.csv", index=False)

# ---------------------------------------------------------------------------
# 1F. Disagreement Patterns & Difficult Images
# ---------------------------------------------------------------------------
dis = mat[mat["status"] == "disagreement"].copy()
combo_counts = Counter()
for _, r in dis.iterrows():
    lbls = sorted([r[k] for k in ("A", "B", "C") if r[k] in CLASSES])
    combo_counts[" | ".join(lbls)] += 1

dis_rows = [{"combination": k, "count": v, "pct_of_disagreements": round(100 * v / len(dis), 2)} for k, v in combo_counts.most_common()]
pd.DataFrame(dis_rows).to_csv(OUT / "DISAGREEMENT_ANALYSIS.csv", index=False)

# Rank difficult images: 3-way disagreement (n_unique == 3) first, then TIE, then 2-vs-1
dis["difficulty_rank_score"] = dis["n_unique"] * 10 + (dis["majority_label"] == "TIE").astype(int) * 5
diff_sorted = dis.sort_values(["difficulty_rank_score", "batch", "image_id"], ascending=[False, True, True])
diff_sorted[["image_id", "batch", "A", "B", "C", "n_available", "n_unique", "majority_label", "has_paper_entry", "missing_annotation"]].to_csv(OUT / "DIFFICULT_IMAGES.csv", index=False)

# Save summary JSON
summary = {
    "total_annotations": len(df),
    "unique_images": int(df["image_id"].nunique()),
    "unanimous_images": n_unanimous,
    "unanimous_pct": round(100 * n_unanimous / 450, 2),
    "disagreement_images": n_disagree,
    "disagreement_pct": round(100 * n_disagree / 450, 2),
    "pairwise_agreement": pair_rows,
    "entry_method_summary": em_rows,
    "top_disagreement_combinations": dis_rows[:10],
}
with open(OUT / "phase1_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

print("PHASE 1 ANALYSIS COMPLETE")
print(json.dumps(summary, indent=2))
