"""Phase 4: Baseline Model Selection and 5-Fold Stratified OOF Uncertainty."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

ROOT = Path(r"D:\Torodo\Task 3\torodo-ai-machine-learning-task-3")
OUT = ROOT / "AUDIT_PHASE_4"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT))
from patch_features import patch_features

CLASSES = ["ok", "hole", "stain", "broken_end", "slub"]
SEED = 42

hr = pd.read_csv(ROOT / "AUDIT_PHASE_3" / "HOUSE_RULE_LABELS.csv", keep_default_na=False)
elig = hr[hr["eligible"] == True].copy().reset_index(drop=True)
assert len(elig) == 441

# Load images & compute HOG-like / pixel / patch_features
X_pix = []
X_pf = []
for img_id in elig["image_id"]:
    p = ROOT / "images" / "train" / f"{img_id}.png"
    arr = np.asarray(Image.open(p).convert("L"), dtype=float)
    X_pix.append(arr.ravel() / 255.0)
    X_pf.append(patch_features(arr))

X_pix = np.array(X_pix)
X_pf = np.array(X_pf)
y = elig["house_rule_label"].values

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

candidates = {
    "LogReg_PatchFeatures": (make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, random_state=SEED)), X_pf),
    "RBF_SVM_PatchFeatures": (make_pipeline(StandardScaler(), SVC(kernel="rbf", C=2.0, probability=True, random_state=SEED)), X_pf),
    "RF_PatchFeatures": (RandomForestClassifier(n_estimators=200, random_state=SEED), X_pf),
    "LogReg_Pixels": (make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, C=0.1, random_state=SEED)), X_pix),
}

cv_results = {}
best_name = None
best_f1 = -1.0
best_probs = None

for name, (clf, X_feat) in candidates.items():
    probs = cross_val_predict(clf, X_feat, y, cv=cv, method="predict_proba")
    preds = clf.classes_[np.argmax(probs, axis=1)] if hasattr(clf, "classes_") else np.array(sorted(CLASSES))[np.argmax(probs, axis=1)]
    # cross_val_predict sorts classes alphabetically
    sorted_classes = sorted(CLASSES)
    preds = np.array(sorted_classes)[np.argmax(probs, axis=1)]
    acc = float(accuracy_score(y, preds))
    mf1 = float(f1_score(y, preds, labels=CLASSES, average="macro"))
    cv_results[name] = {"accuracy": round(acc, 4), "macro_f1": round(mf1, 4)}
    if mf1 > best_f1:
        best_f1 = mf1
        best_name = name
        best_probs = probs

sorted_classes = sorted(CLASSES)
best_preds = np.array(sorted_classes)[np.argmax(best_probs, axis=1)]

# OOF DataFrame
oof_df = elig[["image_id", "batch", "A", "B", "C", "house_rule_label", "decision_status"]].copy()
oof_df["model_pred"] = best_preds
for idx, c in enumerate(sorted_classes):
    oof_df[f"prob_{c}"] = np.round(best_probs[:, idx], 4)

# Confidence in assigned house_rule_label
hr_idx = [sorted_classes.index(lbl) for lbl in y]
oof_df["prob_house_rule"] = np.round([best_probs[i, hr_idx[i]] for i in range(len(y))], 4)
oof_df["max_prob"] = np.round(np.max(best_probs, axis=1), 4)
oof_df["disagrees_with_hr"] = oof_df["model_pred"] != oof_df["house_rule_label"]

oof_df.to_csv(OUT / "baseline_oof_predictions.csv", index=False)

# Uncertain images ranked by lowest prob_house_rule
uncertain = oof_df.sort_values(["prob_house_rule", "max_prob"], ascending=[True, True])
uncertain.to_csv(OUT / "uncertain_images.csv", index=False)

# Classification report & confusion matrix
rep = classification_report(y, best_preds, labels=CLASSES, output_dict=True)
pd.DataFrame(rep).T.to_csv(OUT / "baseline_classification_report.csv")

cm = confusion_matrix(y, best_preds, labels=CLASSES)
fig, ax = plt.subplots(figsize=(6, 5))
im = ax.imshow(cm, cmap="Blues")
ax.set_xticks(range(len(CLASSES)))
ax.set_yticks(range(len(CLASSES)))
ax.set_xticklabels(CLASSES, rotation=45, ha="right")
ax.set_yticklabels(CLASSES)
for i in range(len(CLASSES)):
    for j in range(len(CLASSES)):
        ax.text(j, i, str(cm[i, j]), ha="center", va="center", color="white" if cm[i, j] > cm.max() / 2 else "black")
ax.set_title(f"Baseline OOF Confusion Matrix ({best_name})")
ax.set_xlabel("Predicted")
ax.set_ylabel("House-Rule Label")
plt.tight_layout()
plt.savefig(OUT / "baseline_confusion_matrix.png", dpi=150)
plt.close()

metrics = {
    "selected_model": best_name,
    "cv_candidates": cv_results,
    "n_eligible": len(elig),
    "oof_accuracy": cv_results[best_name]["accuracy"],
    "oof_macro_f1": cv_results[best_name]["macro_f1"],
}
with open(OUT / "baseline_metrics.json", "w", encoding="utf-8") as f:
    json.dump(metrics, f, indent=2)

print("PHASE 4 COMPLETE")
print(json.dumps(metrics, indent=2))
