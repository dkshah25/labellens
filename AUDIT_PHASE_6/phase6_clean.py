"""Phase 6: Combine Cleaning, Row-Shift, and Visual Review into Final Cleaned Labels."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(r"D:\Torodo\Task 3\torodo-ai-machine-learning-task-3")
OUT = ROOT / "AUDIT_PHASE_6"
OUT.mkdir(parents=True, exist_ok=True)

hr = pd.read_csv(ROOT / "AUDIT_PHASE_3" / "HOUSE_RULE_LABELS.csv", keep_default_na=False)
oof = pd.read_csv(ROOT / "AUDIT_PHASE_4" / "baseline_oof_predictions.csv", keep_default_na=False)
rev = pd.read_csv(ROOT / "AUDIT_PHASE_5" / "MODEL_ASSISTED_REVIEW.csv", keep_default_na=False)

oof_map = oof.set_index("image_id").to_dict(orient="index")
rev_map = rev.set_index("image_id").to_dict(orient="index")

audit_rows = []
clean_rows = []

for _, r in hr.iterrows():
    img_id = r["image_id"]
    orig_lbls = f"A={r['A']};B={r['B']};C={r['C']}"
    hr_lbl = r["house_rule_label"]
    batch = int(r["batch"])

    if not r["eligible"]:
        audit_rows.append({
            "image_id": img_id,
            "original_labels": orig_lbls,
            "house_rule_label": hr_lbl,
            "model_suggestion": "",
            "model_confidence": "",
            "review_label": "",
            "final_label": "",
            "action": "REMOVE",
            "reason": "Excluded in Phase 3 hygiene (train-gold duplicate or unusable near-black frame)",
            "correction_source": "HYGIENE_EXCLUSION",
            "confidence": "Confirmed",
            "batch": batch,
            "review_status": "COMPLETED",
        })
        continue

    m_info = oof_map[img_id]
    m_pred = m_info["model_pred"]
    m_conf = m_info["max_prob"]

    if img_id in rev_map:
        rv = rev_map[img_id]
        action = rv["action"]
        rev_lbl = rv["review_label"]
        reason = rv["reason"]
        if action == "UNCERTAIN":
            audit_rows.append({
                "image_id": img_id,
                "original_labels": orig_lbls,
                "house_rule_label": hr_lbl,
                "model_suggestion": m_pred,
                "model_confidence": m_conf,
                "review_label": "",
                "final_label": "",
                "action": "UNCERTAIN",
                "reason": reason,
                "correction_source": "MODEL_ASSISTED_REVIEW",
                "confidence": "Low",
                "batch": batch,
                "review_status": "PENDING_HUMAN_REVIEW",
            })
            continue
        final_lbl = rev_lbl
        src = "MODEL_ASSISTED_REVIEW"
        status = "COMPLETED"
    else:
        action = "KEEP"
        rev_lbl = hr_lbl
        final_lbl = hr_lbl
        reason = f"Retained via {r['rule']}"
        src = "HOUSE_RULE"
        status = "COMPLETED"

    audit_rows.append({
        "image_id": img_id,
        "original_labels": orig_lbls,
        "house_rule_label": hr_lbl,
        "model_suggestion": m_pred,
        "model_confidence": m_conf,
        "review_label": rev_lbl,
        "final_label": final_lbl,
        "action": action,
        "reason": reason,
        "correction_source": src,
        "confidence": "High" if r["decision_status"] == "UNANIMOUS" else "Medium",
        "batch": batch,
        "review_status": status,
    })
    clean_rows.append({"image_id": img_id, "final_label": final_lbl})

audit_df = pd.DataFrame(audit_rows)
clean_df = pd.DataFrame(clean_rows)

audit_df.to_csv(OUT / "label_audit.csv", index=False)
clean_df.to_csv(OUT / "clean_labels.csv", index=False)

stats = audit_df["action"].value_counts().reset_index()
stats.columns = ["action", "count"]
stats.to_csv(OUT / "CLEAN_LABEL_STATISTICS.csv", index=False)

summary = {
    "total_images": len(audit_df),
    "action_counts": audit_df["action"].value_counts().to_dict(),
    "clean_labels_count": len(clean_df),
    "class_distribution_clean": clean_df["final_label"].value_counts().to_dict(),
}
with open(OUT / "phase6_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

print("PHASE 6 COMPLETE")
print(json.dumps(summary, indent=2))
