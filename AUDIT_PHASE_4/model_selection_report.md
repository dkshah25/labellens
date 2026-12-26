# Model Selection Report (Phase 4)

- **Evaluation protocol:** 5-fold stratified cross-validation (`random_state=42`) on the **441** eligible training images using `house_rule_label`. Gold-set images and labels were **not** used.
- **Candidates evaluated:**
  - `RBF_SVM_PatchFeatures` (`StandardScaler` + `SVC(kernel='rbf', C=2.0, probability=True)`): **Accuracy = 0.7619, Macro-F1 = 0.7488** (Selected)
  - `RF_PatchFeatures` (`RandomForestClassifier(n_estimators=200)`): Accuracy = 0.7619, Macro-F1 = 0.7473
  - `LogReg_PatchFeatures` (`StandardScaler` + `LogisticRegression`): Accuracy = 0.7483, Macro-F1 = 0.7317
  - `LogReg_Pixels` (`StandardScaler` + `LogisticRegression` on raw 48x48 pixels): Accuracy = 0.4694, Macro-F1 = 0.3788
- **Selected primary model:** `RBF_SVM_PatchFeatures` (frozen for all Phase 7 comparisons).
