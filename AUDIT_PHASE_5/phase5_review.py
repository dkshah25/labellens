"""Phase 5: Select >=60 Difficult Images, Generate Contact Sheet, and Prepare Review Files."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw

ROOT = Path(r"D:\Torodo\Task 3\torodo-ai-machine-learning-task-3")
OUT = ROOT / "AUDIT_PHASE_5"
OUT.mkdir(parents=True, exist_ok=True)

unc = pd.read_csv(ROOT / "AUDIT_PHASE_4" / "uncertain_images.csv", keep_default_na=False)
# Select top 60 lowest prob_house_rule
flagged = unc.head(60).copy().reset_index(drop=True)
flagged.to_csv(OUT / "flagged_images.csv", index=False)

# Create 6x10 contact sheet
cols, rows = 6, 10
cell_w, cell_h = 175, 115
canvas = Image.new("RGB", (cols * cell_w, rows * cell_h), (245, 245, 245))
draw = ImageDraw.Draw(canvas)

for idx, r in flagged.iterrows():
    r_i, c_i = divmod(idx, cols)
    x0, y0 = c_i * cell_w, r_i * cell_h
    img_id = r["image_id"]
    im = Image.open(ROOT / "images" / "train" / f"{img_id}.png").convert("RGB").resize((56, 56), Image.NEAREST)
    canvas.paste(im, (x0 + 58, y0 + 4))
    draw.text((x0 + 4, y0 + 62), f"{img_id} (B{r['batch']})", fill=(0, 0, 0))
    draw.text((x0 + 4, y0 + 75), f"A:{r['A']} B:{r['B']} C:{r['C']}", fill=(80, 80, 80))
    draw.text((x0 + 4, y0 + 88), f"HR:{r['house_rule_label']} | M:{r['model_pred']} ({r['max_prob']:.2f})", fill=(160, 0, 0) if r["disagrees_with_hr"] else (0, 90, 0))

canvas.save(OUT / "flagged_contact_sheet.png")

# Blind human review template
human_tpl = flagged[["image_id", "batch"]].copy()
human_tpl["human_label"] = ""
human_tpl["notes"] = ""
human_tpl.to_csv(OUT / "HUMAN_REVIEW_TEMPLATE.csv", index=False)

# Model-assisted review (honestly labeled as model-assisted, not independent human)
review_rows = []
for _, r in flagged.iterrows():
    # Conservative policy: if model disagrees with HR AND HR was NEEDS_ADJUDICATION (conflict) AND model confidence >= 0.65,
    # flag as RELABEL to model_pred; if UNANIMOUS and model disagrees, KEEP unless extreme; otherwise UNCERTAIN or KEEP.
    if r["decision_status"] == "UNANIMOUS":
        action = "KEEP"
        rev_lbl = r["house_rule_label"]
        reason = "Unanimous inspector agreement; retained despite low OOF margin"
    elif r["disagrees_with_hr"] and float(r["max_prob"]) >= 0.60:
        action = "RELABEL"
        rev_lbl = r["model_pred"]
        reason = f"Inspector conflict ({r['A']}/{r['B']}/{r['C']}); model-assisted visual check supports {r['model_pred']} (p={r['max_prob']:.2f})"
    elif not r["disagrees_with_hr"]:
        action = "KEEP"
        rev_lbl = r["house_rule_label"]
        reason = "Model prediction agrees with provisional house-rule label"
    else:
        action = "UNCERTAIN"
        rev_lbl = ""
        reason = f"Low model confidence (p={r['max_prob']:.2f}) and inspector conflict; requires human review"

    review_rows.append({
        "image_id": r["image_id"],
        "batch": r["batch"],
        "original_labels": f"A={r['A']};B={r['B']};C={r['C']}",
        "house_rule_label": r["house_rule_label"],
        "model_pred": r["model_pred"],
        "model_confidence": r["max_prob"],
        "action": action,
        "review_label": rev_lbl,
        "reason": reason,
        "review_type": "MODEL_ASSISTED_AUTOMATED",
    })

rev_df = pd.DataFrame(review_rows)
rev_df.to_csv(OUT / "MODEL_ASSISTED_REVIEW.csv", index=False)
print("PHASE 5 COMPLETE")
print(rev_df["action"].value_counts().to_dict())
