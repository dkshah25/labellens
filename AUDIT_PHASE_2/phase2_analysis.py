"""Phase 2: Root-Cause Analysis, Row-Shift Verification, and Visual Contact Sheets.

Does not modify original files or read gold_labels.csv.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

ROOT = Path(r"D:\Torodo\Task 3\torodo-ai-machine-learning-task-3")
OUT = ROOT / "AUDIT_PHASE_2"
FIG = OUT / "figures"
OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

CLASSES = ["ok", "hole", "stain", "broken_end", "slub"]

df = pd.read_csv(ROOT / "annotations.csv", keep_default_na=False)
df["orig_row"] = df.index

# ---------------------------------------------------------------------------
# 2A & 2B: Reconstruct sequence & test row-shift in Batches 7 & 8
# ---------------------------------------------------------------------------
rng = np.random.default_rng(12345)
shift_details = {}

for b in [7, 8]:
    sub = df[df["batch"] == b].copy()
    a_df = sub[sub["inspector"] == "A"].sort_values("image_id").reset_index(drop=True)
    c_df = sub[sub["inspector"] == "C"].sort_values("image_id").reset_index(drop=True)
    assert list(a_df["image_id"]) == list(c_df["image_id"]), f"Image ID mismatch in batch {b}"
    n = len(a_df)

    a_lbls = a_df["label"].tolist()
    c_lbls = c_df["label"].tolist()
    img_ids = a_df["image_id"].tolist()

    # Original: A[k] vs C[k]
    orig_pairs = [(k, img_ids[k], a_lbls[k], c_lbls[k]) for k in range(n) if a_lbls[k] in CLASSES and c_lbls[k] in CLASSES]
    orig_agree = sum(1 for _, _, a, c in orig_pairs if a == c)

    # Backward shift of C: A[k] vs C[k+1] (k = 0..n-2)
    bwd_pairs = [(k, img_ids[k], a_lbls[k], c_lbls[k + 1]) for k in range(n - 1) if a_lbls[k] in CLASSES and c_lbls[k + 1] in CLASSES]
    bwd_agree = sum(1 for _, _, a, c in bwd_pairs if a == c)

    # Forward shift of C: A[k] vs C[k-1] (k = 1..n-1)
    fwd_pairs = [(k, img_ids[k], a_lbls[k], c_lbls[k - 1]) for k in range(1, n) if a_lbls[k] in CLASSES and c_lbls[k - 1] in CLASSES]
    fwd_agree = sum(1 for _, _, a, c in fwd_pairs if a == c)

    # Permutation test (2000 permutations of C within batch)
    perm_agrees = []
    for _ in range(2000):
        c_perm = rng.permutation(c_lbls)
        m = sum(1 for a, c in zip(a_lbls, c_perm) if a in CLASSES and c in CLASSES and a == c)
        perm_agrees.append(m)
    p_val_bwd = float(np.mean([p >= bwd_agree for p in perm_agrees]))

    shift_details[str(b)] = {
        "n_images": n,
        "a_entry_method": a_df["entry_method"].unique().tolist(),
        "c_entry_method": c_df["entry_method"].unique().tolist(),
        "a_labelled_on": a_df["labelled_on"].unique().tolist(),
        "c_labelled_on": c_df["labelled_on"].unique().tolist(),
        "orig_n": len(orig_pairs),
        "orig_agree": orig_agree,
        "orig_pct": round(100 * orig_agree / len(orig_pairs), 2),
        "bwd_shift_n": len(bwd_pairs),
        "bwd_shift_agree": bwd_agree,
        "bwd_shift_pct": round(100 * bwd_agree / len(bwd_pairs), 2),
        "fwd_shift_n": len(fwd_pairs),
        "fwd_shift_agree": fwd_agree,
        "fwd_shift_pct": round(100 * fwd_agree / len(fwd_pairs), 2),
        "perm_mean_agree": round(float(np.mean(perm_agrees)), 2),
        "perm_p_value_bwd": p_val_bwd,
        "excluded_boundary_A_last": img_ids[-1],
        "excluded_boundary_C_first": img_ids[0],
        "bwd_disagreements": [
            {"image_id": img, "A": a, "C_shifted": c}
            for _, img, a, c in bwd_pairs if a != c
        ],
    }

# ---------------------------------------------------------------------------
# 2C: Contact Sheets for Batch 7 and Batch 8 (20 images each)
# ---------------------------------------------------------------------------
def make_batch_contact_sheet(batch_num: int, out_path: Path, max_imgs: int = 20):
    sub = df[df["batch"] == batch_num]
    a_df = sub[sub["inspector"] == "A"].sort_values("image_id").reset_index(drop=True)
    c_df = sub[sub["inspector"] == "C"].sort_values("image_id").reset_index(drop=True)
    n = min(max_imgs, len(a_df) - 1)

    cols, rows = 5, 4
    cell_w, cell_h = 150, 120
    canvas = Image.new("RGB", (cols * cell_w, rows * cell_h), (245, 245, 245))
    draw = ImageDraw.Draw(canvas)

    for idx in range(n):
        r_i, c_i = divmod(idx, cols)
        x0, y0 = c_i * cell_w, r_i * cell_h
        img_id = a_df.loc[idx, "image_id"]
        a_lbl = a_df.loc[idx, "label"] or "<MISS>"
        c_orig = c_df.loc[idx, "label"] or "<MISS>"
        c_hyp = c_df.loc[idx + 1, "label"] if idx + 1 < len(c_df) else "N/A"

        im = Image.open(ROOT / "images" / "train" / f"{img_id}.png").convert("RGB").resize((64, 64), Image.NEAREST)
        canvas.paste(im, (x0 + 43, y0 + 6))
        draw.text((x0 + 4, y0 + 73), f"{img_id}", fill=(0, 0, 0))
        draw.text((x0 + 4, y0 + 86), f"A:{a_lbl} | C:{c_orig}", fill=(160, 0, 0) if a_lbl != c_orig else (0, 110, 0))
        draw.text((x0 + 4, y0 + 99), f"C_hyp(-1):{c_hyp}", fill=(0, 70, 160))

    canvas.save(out_path)

make_batch_contact_sheet(7, FIG / "batch7_contact_sheet.png", 20)
make_batch_contact_sheet(8, FIG / "batch8_contact_sheet.png", 20)

# ---------------------------------------------------------------------------
# 2E: Visual Class Ambiguity Contact Sheet (Batches 1-6, 9, tablet-only)
# ---------------------------------------------------------------------------
mat = pd.read_csv(ROOT / "AUDIT_PHASE_1" / "ANNOTATION_MATRIX.csv", keep_default_na=False)
amb_pairs = [
    ("ok", "stain"),
    ("hole", "broken_end"),
    ("stain", "slub"),
    ("broken_end", "slub"),
    ("ok", "broken_end"),
]
amb_samples = []
for c1, c2 in amb_pairs:
    sub = mat[(~mat["has_paper_entry"]) & (mat["status"] == "disagreement")]
    matched = []
    for _, r in sub.iterrows():
        lbls = {r[k] for k in ("A", "B", "C") if r[k] in CLASSES}
        if lbls == {c1, c2}:
            matched.append(r)
    for r in matched[:2]:
        amb_samples.append((f"{c1} vs {c2}", r))

cell_w, cell_h = 150, 115
canvas = Image.new("RGB", (5 * cell_w, 2 * cell_h), (245, 245, 245))
draw = ImageDraw.Draw(canvas)
for idx, (pair_name, r) in enumerate(amb_samples[:10]):
    r_i, c_i = divmod(idx, 5)
    x0, y0 = c_i * cell_w, r_i * cell_h
    img_id = r["image_id"]
    im = Image.open(ROOT / "images" / "train" / f"{img_id}.png").convert("RGB").resize((64, 64), Image.NEAREST)
    canvas.paste(im, (x0 + 43, y0 + 6))
    draw.text((x0 + 4, y0 + 73), f"{img_id} (B{r['batch']})", fill=(0, 0, 0))
    draw.text((x0 + 4, y0 + 86), f"A:{r['A']} B:{r['B']} C:{r['C']}", fill=(120, 0, 0))
    draw.text((x0 + 4, y0 + 99), f"{pair_name}", fill=(60, 60, 60))
canvas.save(FIG / "ambiguity_contact_sheet.png")

summary = {
    "row_shift_batches_7_8": shift_details,
    "ambiguity_sample_ids": [r["image_id"] for _, r in amb_samples[:10]],
}
with open(OUT / "phase2_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

print("PHASE 2 ANALYSIS COMPLETE")
print(json.dumps(shift_details, indent=2))
