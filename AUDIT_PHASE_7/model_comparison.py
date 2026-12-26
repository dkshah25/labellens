"""Phase 7: Final 3-Way Model Comparison on the Isolated 120-Image Gold Set."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

ROOT = Path(r"D:\Torodo\Task 3\torodo-ai-machine-learning-task-3")
OUT = ROOT / "AUDIT_PHASE_7"
CM_DIR = OUT / "GOLD_CONFUSION_MATRICES"
OUT.mkdir(parents=True, exist_ok=True)
CM_DIR.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT))
from patch_features import patch_features

CLASSES = ["ok", "hole", "stain", "broken_end", "slub"]
SEED = 42

# Load gold set (ONLY for final evaluation)
gold_df = pd.read_csv(ROOT / "gold_labels.csv", keep_default_na=False)
assert len(gold_df) == 120
X_gold = np.array([patch_features(ROOT / "images" / "gold" / f"{img_id}.png") for img_id in gold_df["image_id"]])
y_gold = gold_df["label"].values

# Load training sets
hr = pd.read_csv(ROOT / "AUDIT_PHASE_3" / "HOUSE_RULE_LABELS.csv", keep_default_na=False)
elig_hr = hr[hr["eligible"] == True].copy()
unan_hr = elig_hr[elig_hr["decision_status"] == "UNANIMOUS"].copy()
clean_df = pd.read_csv(ROOT / "AUDIT_PHASE_6" / "clean_labels.csv", keep_default_na=False)

strategies = {
    "A_HOUSE_RULE": (elig_hr["image_id"].tolist(), elig_hr["house_rule_label"].tolist()),
    "B_UNANIMOUS_ONLY": (unan_hr["image_id"].tolist(), unan_hr["house_rule_label"].tolist()),
    "C_FINAL_CLEANED": (clean_df["image_id"].tolist(), clean_df["final_label"].tolist()),
}

results_rows = []
rep_rows = []
preds_by_strategy = {}

for name, (img_ids, labels) in strategies.items():
    X_tr = np.array([patch_features(ROOT / "images" / "train" / f"{i}.png") for i in img_ids])
    y_tr = np.array(labels)

    clf = make_pipeline(StandardScaler(), SVC(kernel="rbf", C=2.0, probability=True, random_state=SEED))
    clf.fit(X_tr, y_tr)
    y_pred = clf.predict(X_gold)
    preds_by_strategy[name] = y_pred

    acc = float(accuracy_score(y_gold, y_pred))
    mf1 = float(f1_score(y_gold, y_pred, labels=CLASSES, average="macro"))
    results_rows.append({
        "strategy": name,
        "n_train": len(img_ids),
        "n_excluded_from_450": 450 - len(img_ids),
        "gold_accuracy": round(acc, 4),
        "gold_macro_f1": round(mf1, 4),
    })

    rep = classification_report(y_gold, y_pred, labels=CLASSES, output_dict=True)
    for c in CLASSES:
        rep_rows.append({
            "strategy": name,
            "class": c,
            "precision": round(rep[c]["precision"], 4),
            "recall": round(rep[c]["recall"], 4),
            "f1": round(rep[c]["f1-score"], 4),
            "support": int(rep[c]["support"]),
        })

    cm = confusion_matrix(y_gold, y_pred, labels=CLASSES)
    pd.DataFrame(cm, index=CLASSES, columns=CLASSES).to_csv(CM_DIR / f"{name}_cm.csv")

pd.DataFrame(results_rows).to_csv(OUT / "GOLD_EVALUATION_RESULTS.csv", index=False)
pd.DataFrame(rep_rows).to_csv(OUT / "GOLD_CLASSIFICATION_REPORTS.csv", index=False)

# Paired bootstrap 95% CI for macro-F1 differences (C - A, C - B)
rng = np.random.default_rng(SEED)
boot_ca, boot_cb = [], []
n_g = len(y_gold)
for _ in range(1000):
    idx = rng.integers(0, n_g, size=n_g)
    f1_a = f1_score(y_gold[idx], preds_by_strategy["A_HOUSE_RULE"][idx], labels=CLASSES, average="macro", zero_division=0)
    f1_b = f1_score(y_gold[idx], preds_by_strategy["B_UNANIMOUS_ONLY"][idx], labels=CLASSES, average="macro", zero_division=0)
    f1_c = f1_score(y_gold[idx], preds_by_strategy["C_FINAL_CLEANED"][idx], labels=CLASSES, average="macro", zero_division=0)
    boot_ca.append(f1_c - f1_a)
    boot_cb.append(f1_c - f1_b)

summary = {
    "results": results_rows,
    "macro_f1_diff_C_minus_A": {
        "point_est": round(results_rows[2]["gold_macro_f1"] - results_rows[0]["gold_macro_f1"], 4),
        "ci_95": [round(float(np.percentile(boot_ca, 2.5)), 4), round(float(np.percentile(boot_ca, 97.5)), 4)],
    },
    "macro_f1_diff_C_minus_B": {
        "point_est": round(results_rows[2]["gold_macro_f1"] - results_rows[1]["gold_macro_f1"], 4),
        "ci_95": [round(float(np.percentile(boot_cb, 2.5)), 4), round(float(np.percentile(boot_cb, 97.5)), 4)],
    },
}
with open(OUT / "phase7_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

print("PHASE 7 COMPLETE")
print(json.dumps(summary, indent=2))
