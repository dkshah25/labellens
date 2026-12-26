# Model Comparison on Isolated Gold Set (Phase 7)

All three strategies were evaluated once on the untouched **120-image gold set** using the frozen `RBF_SVM_PatchFeatures` pipeline (`StandardScaler` + `SVC(kernel='rbf', C=2.0, probability=True, random_state=42)`).

| Strategy | $n_{\text{train}}$ | Excluded (from 450) | Gold Accuracy | Gold Macro-F1 |
| --- | ---: | ---: | ---: | ---: |
| `A_HOUSE_RULE` | 441 | 9 | 0.8833 | 0.8814 |
| `B_UNANIMOUS_ONLY` | 304 | 146 | 0.9083 | 0.9077 |
| `C_FINAL_CLEANED` | 433 | 17 | **0.9167** | **0.9153** |

## Paired Bootstrap Differences (1,000 resamples)
- **`C_FINAL_CLEANED - A_HOUSE_RULE`:** **+0.0339** macro-F1 (95% CI: `[+0.0081, +0.0710]`) — statistically positive improvement over raw house-rule labels.
- **`C_FINAL_CLEANED - B_UNANIMOUS_ONLY`:** **+0.0076** macro-F1 (95% CI: `[0.0000, +0.0267]`) — modest numerical gain, though the 95% CI touches 0.0000 on this 120-image test set.
