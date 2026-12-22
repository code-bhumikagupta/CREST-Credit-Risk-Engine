# CREST — Feature Selection and Data Policy

**Status:** Draft — Day 3  
**Prediction point:** Loan origination, after finalized loan terms  
**Dataset:** LendingClub accepted loans, 2007–2018 Q4

## 1. Prediction Objective

CREST's initial model will classify historical loan outcomes:

- Fully Paid = 0
- Charged Off = 1

The initial eligible cohort contains 1,345,310 records.

The historical Charged Off fraction is approximately 19.96%.
This is not a calibrated 12-month Probability of Default (PD).
The initial model is a historical loan-outcome classifier.

## 2. Prediction-Time Information

The prediction is made at loan origination, after loan terms
have been finalized.

Candidate predictors must represent information available
at or before this prediction point.

Exclude post-origination information, including repayment
history, recoveries, hardship arrangements, and settlements.

Use issue_d for chronological splitting, not as a model predictor.

## 3. Initial Candidate Predictors

The following 22 fields are retained for baseline review:

- loan_amnt
- funded_amnt
- term
- int_rate
- installment
- grade
- emp_length
- home_ownership
- annual_inc
- verification_status
- dti
- delinq_2yrs
- fico_range_low
- fico_range_high
- inq_last_6mths
- open_acc
- pub_rec
- revol_bal
- revol_util
- total_acc
- purpose
- application_type

These are candidates, not yet a finalized modelling matrix.

## 4. Model Comparison

### Model A — Underwriting-aware

Includes grade and int_rate.

These fields reflect lender underwriting and pricing decisions
available at the selected prediction point.

### Model B — Borrower-risk-only

Excludes grade and int_rate.

This model tests how much predictive information is available
without lender-assigned risk grade and loan pricing.

### Deferred field

sub_grade is deferred initially to avoid using it alongside
grade before its incremental value is evaluated.

## 5. Reporting-era Features

The following 11 features show a strong reporting-era missingness
pattern: they are almost entirely unavailable before 2015.

- inq_last_12m
- inq_fi
- max_bal_bc
- open_acc_6m
- open_il_12m
- open_il_24m
- open_rv_12m
- open_rv_24m
- total_bal_il
- total_cu_tl
- open_act_il

**Decision:** Exclude these from the all-years baseline.

They may be reconsidered in a separate recent-vintage model.

## 6. Other Deferred Features

### il_util

Missingness varies substantially by year, and within-year
outcome differences are inconsistent.

**Decision:** Exclude from the all-years baseline.
Reconsider for a later-period model after further validation.

### mths_since_last_record

This field has approximately 83% missingness.
Missing records almost always have pub_rec = 0 in the audit.

Its missingness may carry meaning, but the feature is highly
incomplete and its relationship with outcomes varies by year.

**Decision:** Exclude from the initial baseline.
Retain pub_rec as a candidate predictor.

### Other high-missingness fields

Defer fields with substantial missingness until their meaning,
availability, and incremental value are reviewed.

Do not automatically replace missing values with zero.

## 7. Special Values and Data Quality

- Preserve the original raw dataset unchanged.
- dti = 999 is provisionally treated as a special/sentinel value.
- In the processed dataset, investigate converting dti = 999
  to missing and optionally adding a dti_is_999 indicator.
- dti = -1 requires separate review.
- Do not automatically delete unusual but potentially valid
  observations.
- Investigate missingness before choosing imputation methods.

## 8. Target and Observation Limitations

The current target uses final historical loan outcomes:
Fully Paid and Charged Off.

The available timeline audit did not establish a reliable,
uniform observation or censoring date for every loan.

Therefore, do not describe the initial model output as a
fixed-horizon or calibrated 12-month PD.

Current, late, grace-period, unresolved Default, missing-status,
and credit-policy-exception records are excluded from the
initial binary modelling cohort.

## 9. Methodological Guardrails

- Split data chronologically using issue_d.
- Fit imputers and preprocessing only on training data.
- Avoid post-origination information and target leakage.
- Compare Model A and Model B on the same evaluation periods.
- Evaluate class imbalance and probability calibration.
- Report limitations and avoid unsupported compliance claims.
- Treat CREST as an educational/research prototype, not a
  production or regulatory-compliant banking system.

## 10. Pending Decisions

- Final review of the candidate predictor list.
- Review of dti = -1 and dti = 999 treatment.
- Decide missing-value handling and categorical encoding.
- Define chronological train, validation, and test periods.
- Decide whether a separate recent-vintage model is justified.
- Define a defensible fixed-horizon PD methodology as a
  future enhancement.

---

**Document status:** Draft. No raw or processed dataset was
modified while preparing this policy.

## 11. Resolved-Loan Selection Bias

The initial modelling cohort includes only Fully Paid and
Charged Off loans. Current, late, grace-period, and other
unresolved loans are excluded.

This creates a potential resolved-loan selection bias.
Recent loans and longer-term loans may be less likely to have
reached a final outcome by the dataset observation date.

Consequently:

- The 19.96% Charged Off fraction applies only to the selected
  resolved-loan cohort.
- It must not be interpreted as the default rate across all
  originated loans.
- Model performance may be affected by the exclusion of
  unresolved loans.
- Chronological evaluation must account for differences in
  loan maturity and outcome availability.

A future version should investigate survival analysis,
censoring-aware methods, or a carefully defined fixed-horizon
default target.

The initial model remains a historical resolved-loan
outcome classifier.

## 12. Confirmed Data and Evaluation Decisions

### DTI special values

The raw dataset will remain unchanged.

- DTI = 999: treat as missing in the processed dataset and create a
  `dti_is_999` indicator.
- DTI = -1: treat as missing in the processed dataset and create a
  `dti_is_negative_sentinel` indicator.
- Preserve both records in the modelling cohort.
- These are provisional data-handling decisions because the dataset
  does not provide authoritative documentation for these special values.

### Outcome-status policy

- Fully Paid: target = 0.
- Charged Off: target = 1.
- Credit-policy exception statuses: exclude from the initial modelling cohort.
- Current, Late, In Grace Period, Default, and missing-status records:
  exclude from the initial modelling cohort.
- The 40 Default records remain excluded until a defensible target
  definition is established.
- Keep credit-policy exceptions separate from unresolved loans when
  describing cohort maturity.

### Initial chronological evaluation design

The proposed split audit supports the following initial design:

- Training: issue years 2007–2011.
- Validation: issue year 2012.
- Testing: issue year 2013.
- Issue year is used to assign periods, not as a model predictor.
- The split is based on the selected Fully Paid and Charged Off cohort.
- The 2013 cohort is nearly mature according to the outcome-maturity
  audit, but the evaluation still represents resolved historical loans,
  not every loan originated in those years.
- Reassess the split if later modelling reveals material problems.

### Proposed split audit results

| Period | Issue years | Loans | Charged Off | Charged-off rate |
|---|---|---:|---:|---:|
| Train | 2007–2011 | 39,786 | 5,670 | 14.25% |
| Validation | 2012 | 53,367 | 8,644 | 16.20% |
| Test | 2013 | 134,804 | 21,024 | 15.60% |

The rates are historical proportions in the selected resolved-loan
cohort. They must not be described as calibrated 12-month PD estimates.

