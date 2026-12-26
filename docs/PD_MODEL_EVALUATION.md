# CREST - PD Model Evaluation Report

Date: 26 December 2026

## 1. Objective

Evaluate six initial Probability of Default (PD) classification pipelines
using the chronological validation cohort (2012).

The models were trained on 2007-2011 data.

The 2013 test cohort and 2014-2018 out-of-primary-evaluation cohort
were not used.

## 2. Validation dataset

- Validation records: 53,367
- Charged-off records: 8,644
- Fully paid records: 44,723
- Historical charged-off fraction: 16.1973%

This is a selected resolved-loan cohort, not a representative
12-month default observation cohort.

## 3. Model comparison

| Feature set | Model | ROC-AUC | PR-AUC | Log Loss | Brier |
|---|---|---:|---:|---:|---:|
| A | Logistic Regression | 0.6772 | 0.2860 | 0.4158 | 0.1281 |
| A | XGBoost | 0.6781 | 0.2862 | 0.4161 | 0.1283 |
| A | LightGBM | 0.6746 | 0.2793 | 0.4182 | 0.1289 |
| B | Logistic Regression | 0.6746 | 0.2845 | 0.4170 | 0.1285 |
| B | XGBoost | 0.6766 | 0.2849 | 0.4167 | 0.1284 |
| B | LightGBM | 0.6723 | 0.2762 | 0.4189 | 0.1291 |

## 4. Provisional model selection

Model A Logistic Regression is retained as the primary candidate.

Reasons:
- Lowest validation log loss.
- Lowest validation Brier score.
- Small train-validation ROC-AUC gap (0.0218).
- Performance is close to XGBoost.

Model A XGBoost is retained as a challenger.
Its ROC-AUC is marginally higher, but its train-validation
gap is larger (0.0939).

LightGBM is not preferred for the current baseline because
of its substantial train-validation gap.

This is a provisional research selection, not a final production decision.

## 5. Classification threshold analysis

At threshold 0.50, Model A Logistic Regression achieved:

- Precision: 0.5141
- Recall: 0.0084
- F1: 0.0166
- True positives: 73
- False negatives: 8,571

At threshold 0.20:

- Precision: 0.2834
- Recall: 0.4306
- F1: 0.3418
- False positives: 9,411
- False negatives: 4,922

A lower threshold increases default detection but also increases
false-positive classifications.

No operational threshold has been selected. A threshold must
ultimately reflect the intended decision and relative costs of
missed defaults and false alarms.

## 6. Calibration assessment

Quantile-based calibration curves were generated using ten bins.

Model A Logistic Regression generally tracks observed default
fractions reasonably closely, but underestimates outcomes in
several middle-risk bins.

XGBoost shows a similar pattern, with larger underestimation
in some middle bins.

Calibration was assessed but no calibration transformation
was fitted.

Brier score and calibration curves do not establish that
the scores are calibrated fixed-horizon PD estimates.

## 7. Important limitations

- The target represents historical Fully Paid versus Charged Off outcomes.
- The label is not a fixed 12-month default event.
- The cohort contains only resolved loans and is subject to selection bias.
- The model has not been validated for IFRS 9 staging or Basel regulatory use.
- The validation period is a single historical vintage (2012).
- No test-set evaluation has been performed.
- No final operational threshold has been approved.
- No formal probability calibration has been fitted.

## 8. Generated files

- src/evaluate_pd_models.py
- models/pd_models/evaluation/validation_metrics.csv
- models/pd_models/evaluation/threshold_comparison.csv
- models/pd_models/evaluation/calibration_curves.csv

## 9. Next steps

1. Investigate LGD and recovery-related fields.
2. Define a transparent historical LGD proxy.
3. Investigate whether reliable exposure at default is available.
4. Define and document an EAD proxy if true EAD is unavailable.
5. Integrate PD, LGD and EAD into the ECL framework in a later stage.

