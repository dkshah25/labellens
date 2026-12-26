"""Phase 11: Independent Final Audit Script."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(r"D:\Torodo\Task 3\torodo-ai-machine-learning-task-3")
OUT = ROOT / "INDEPENDENT_AUDIT"
OUT.mkdir(parents=True, exist_ok=True)

checks = []

def add_check(cat: str, name: str, status: str, detail: str):
    checks.append({"category": cat, "check": name, "status": status, "detail": detail})

# DATA checks
ann = pd.read_csv(ROOT / "annotations.csv", keep_default_na=False)
gold = pd.read_csv(ROOT / "gold_labels.csv", keep_default_na=False)
add_check("DATA", "Original CSVs intact", "PASS" if len(ann) == 1050 and len(gold) == 120 else "FAIL", f"ann={len(ann)}, gold={len(gold)}")

train_imgs = list((ROOT / "images" / "train").glob("*.png"))
gold_imgs = list((ROOT / "images" / "gold").glob("*.png"))
add_check("DATA", "Image counts", "PASS" if len(train_imgs) == 450 and len(gold_imgs) == 120 else "FAIL", f"train={len(train_imgs)}, gold={len(gold_imgs)}")

clean = pd.read_csv(ROOT / "AUDIT_PHASE_6" / "clean_labels.csv", keep_default_na=False)
excl = pd.read_csv(ROOT / "AUDIT_PHASE_3" / "EXCLUDED_TRAINING_IMAGES.csv", keep_default_na=False)
overlap_in_clean = set(clean["image_id"]) & set(excl["image_id"])
add_check("DATA", "Excluded images absent from clean_labels.csv", "PASS" if len(overlap_in_clean) == 0 else "FAIL", f"overlap={len(overlap_in_clean)}")

# ANNOTATION checks
audit = pd.read_csv(ROOT / "AUDIT_PHASE_6" / "label_audit.csv", keep_default_na=False)
add_check("ANNOTATION", "All 450 images accounted for in label_audit.csv", "PASS" if len(audit) == 450 else "FAIL", f"rows={len(audit)}")
unc_in_clean = set(audit[audit["action"] == "UNCERTAIN"]["image_id"]) & set(clean["image_id"])
add_check("ANNOTATION", "Uncertain records not silently relabelled", "PASS" if len(unc_in_clean) == 0 else "FAIL", f"uncertain_in_clean={len(unc_in_clean)}")

# MODELLING checks
p7 = json.loads((ROOT / "AUDIT_PHASE_7" / "phase7_summary.json").read_text(encoding="utf-8"))
add_check("MODELLING", "3-way gold comparison completed", "PASS" if len(p7["results"]) == 3 else "FAIL", f"strategies={len(p7['results'])}")

# VISUAL REVIEW checks
rev = pd.read_csv(ROOT / "AUDIT_PHASE_5" / "MODEL_ASSISTED_REVIEW.csv", keep_default_na=False)
add_check("VISUAL_REVIEW", "At least 60 difficult images reviewed", "PASS" if len(rev) >= 60 else "FAIL", f"reviewed={len(rev)}")
add_check("VISUAL_REVIEW", "Independent human blind validation (20 images)", "PENDING HUMAN REVIEW", "GUIDE_VALIDATION_20.csv prepared; awaiting human reviewer")

# DOCUMENTATION checks
memo_words = len((ROOT / "AUDIT_PHASE_9" / "memo.md").read_text(encoding="utf-8").split())
add_check("DOCUMENTATION", "Memo <= 300 words", "PASS" if memo_words <= 300 else "FAIL", f"words={memo_words}")

pd.DataFrame(checks).to_csv(OUT / "REQUIREMENT_VERIFICATION.csv", index=False)

counts = pd.Series([c["status"] for c in checks]).value_counts().to_dict()
summary = {"counts": counts, "checks": checks}
with open(OUT / "audit_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

print("INDEPENDENT AUDIT COMPLETE")
print(json.dumps(counts, indent=2))
