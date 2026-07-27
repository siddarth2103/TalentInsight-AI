# XGBoost benchmark record

**Source:** `notebooks/3_New_Dataset.ipynb`  
**Model:** XGBoost classifier in a Scikit-learn pipeline  
**Dataset size:** 30,000 AI résumé-screening profiles  
**Split:** 80% training / 20% testing (6,000 profiles)

## Recorded evaluation

| Metric | Value |
| --- | ---: |
| Accuracy | 0.8996666667 |
| ROC-AUC | 0.9654039092 |
| Class 0 precision / recall | 0.84 / 0.82 |
| Class 1 precision / recall | 0.92 / 0.93 |

### Confusion matrix

```text
[[1509,  323],
 [ 279, 3889]]
```

The notebook also saves the trained pipeline to `models/xgb_model.pkl`. These values are reported from the saved notebook output and should be described as an **offline benchmark**, not a production hiring guarantee.
