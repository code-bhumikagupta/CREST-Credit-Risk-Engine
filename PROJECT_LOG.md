# CREST - Project Log

## Day 1 - Project Setup

- Created the CREST project structure.
- Configured Python virtual environment.
- Installed required data science, machine learning, database, visualization, and testing libraries.
- Created requirements.txt and .gitignore.
- Initialized Git and connected the GitHub repository.
- Created the initial project setup commit.

## Day 2 - LendingClub Dataset Acquisition and Exploration

### Dataset Acquisition
- Dataset: All Lending Club Loan Data (2007-2018 Q4).
- Source: Kaggle - wordsforthewise.
- Downloaded the accepted loans compressed CSV.
- Stored raw dataset at:
  data/raw/accepted_2007_to_2018Q4.csv.gz
- Kept the original compressed dataset unchanged.
- Raw data is excluded from Git tracking.

### Dataset Inspection
- Identified 151 columns.
- Total loan records: 2,260,701.
- Dataset includes loan characteristics, borrower information, repayment information, and credit history.
- Identified the need to exclude post-origination information from model predictors.

### Loan Status Analysis
Total records: 2,260,701

- Fully Paid: 1,076,751
- Current: 878,317
- Charged Off: 268,559
- Late (31-120 days): 21,467
- In Grace Period: 8,436
- Late (16-30 days): 4,349
- Other special statuses, defaults, and missing statuses were also identified.

### Initial PD Target Investigation
- Tentative target population: Fully Paid and Charged Off loans.
- Fully Paid: default_flag = 0.
- Charged Off: default_flag = 1.
- Eligible records: 1,345,310.
- This represents historical final loan outcomes, not a calibrated 12-month probability of default.
- Current, late, grace-period, default, missing, and policy-related statuses are excluded from the initial target population pending further methodology review.

### Data Quality Audit
- Eligible records: 1,345,310.
- Unique loan IDs: 1,345,310.
- Duplicate loan IDs: 0.
- Invalid or non-positive loan amounts: 0.
- Missing values identified:
  - emp_length: 78,511 (5.84%).
  - revol_util: 857 (0.06%).
  - dti: 374 (0.03%).
  - inq_last_6mths: 1.

### Feature Analysis
- Examined numerical ranges and categorical distributions.
- Reviewed loan terms, grades, employment length, home ownership, verification status, purpose, and application type.
- Issue dates range from June 2007 through December 2018.
- Identified candidate origination-time features.
- Post-origination repayment and collection fields will not be used as predictors.

### Suspicious-Value Investigation
Investigated unusual values in:
- annual_inc = 0: 361 records.
- annual_inc > 1,000,000: 290 records.
- dti < 0: 2 records.
- dti = 999: 38 records.
- dti > 100: 533 records.
- revol_util > 100: 4,687 records.
- open_acc = 0: 14 records.
- pub_rec > 10: 147 records.
- revol_bal > 500,000: 194 records.
- FICO range difference not equal to 4: 186 records.

No records were deleted or modified during this investigation.

### DTI Sentinel Investigation
- Investigated all 38 eligible records with dti = 999.
- 29 records were Fully Paid; 9 were Charged Off.
- Annual income ranged from $16 to $3,000.
- Loan amounts ranged from $5,000 to $40,000.
- The repeated value of 999 is inconsistent with a meaningful DTI ratio.
- Provisional decision: preserve these records and convert dti = 999 to NaN in the processed dataset.
- The original raw dataset remains unchanged.
- This is a provisional data-cleaning rule, not a confirmed LendingClub encoding specification.

### Scripts Created
1. src/data_inspection.py
2. src/loan_status_analysis.py
3. src/special_status_analysis.py
4. src/pd_data_quality_audit.py
5. src/feature_analysis.py
6. src/suspicious_value_analysis.py
7. src/special_value_distribution.py
8. src/dti_sentinel_investigation.py

### Day 2 Completion Notes
- Completed initial dataset exploration and quality investigations.
- No cleaned modelling dataset has been created yet.
- No machine learning model has been trained yet.
- Cleaning rules, target definition, and feature timing still require review.
- Raw dataset remains unchanged.

## Next Steps
- Finalize data-cleaning rules.
- Validate target definition and observation-window limitations.
- Review feature availability at loan origination.
- Create a reproducible processed dataset.
- Establish chronological training, validation, and test splits.

# Day 3 - Target Definition, Feature Policy and Evaluation Design
Date: 2026-12-22

### Prediction Point
- Defined the prediction point as loan origination, after finalized loan terms.
- This means CREST should use only information available at that point.
- Separated two planned model variants:
  - Model A (underwriting-aware): includes grade and int_rate.
  - Model B (borrower-risk-only): excludes grade and int_rate.
- Deferred sub_grade for the initial modelling version.
- issue_d is reserved for chronological splitting, not model prediction.
- Post-origination repayment, recovery, hardship and settlement information is excluded from predictors.

### Feature Leakage Audit
- Audited all 151 dataset columns.
- Classified 22 fields as initial candidate predictors.
- Classified 49 fields as excluded.
- Marked 80 fields for further review.
- Confirmed that no fields were left unclassified.
- Candidate features remain subject to final availability and quality checks.

### Missingness and Reporting-Era Investigation
- Identified 11 features with strong reporting-era missingness.
- These features are excluded from the all-years baseline because their availability changes substantially across years.
- Investigated il_util and mths_since_last_record and excluded them from the initial baseline.
- Reviewed missingness patterns in other features rather than automatically replacing missing values with zero.
- Found that missingness can represent different things, including reporting changes and potentially meaningful borrower information.

### DTI Negative Sentinel Investigation
- Investigated both records with dti = -1.
- Both records were Fully Paid.
- Decision: preserve both records, treat dti = -1 as missing in the processed dataset, and create dti_is_negative_sentinel.
- Together with the earlier dti = 999 investigation, the planned processed-data indicators are:
  - dti_is_999
  - dti_is_negative_sentinel
- The raw dataset remains unchanged.
- These interpretations remain provisional because authoritative documentation for the special values is unavailable.

### Outcome Timeline and Maturity Investigation
- Investigated issue_d, last_pymnt_d and last_credit_pull_d.
- Established that the available dates do not reliably identify the exact default event date or observation/censoring date.
- Therefore, the initial model must be described as a historical resolved-loan outcome classifier, not a fixed-horizon or calibrated 12-month PD model.
- Separated credit-policy exception statuses from unresolved loan statuses.
- Fully Paid is assigned target 0.
- Charged Off is assigned target 1.
- Credit-policy exceptions, Current, Late, In Grace Period, Default and missing-status records are excluded from the initial modelling cohort.
- The 40 Default records remain excluded pending a defensible target definition.
- Identified resolved-loan selection bias: recent and longer-term loans may be less likely to have reached a final outcome.

### Initial Chronological Evaluation Design
- Audited a proposed chronological split using issue year:
  - Training: 2007-2011.
  - Validation: 2012.
  - Testing: 2013.
- Proposed split results:
  - Training: 39,786 loans; 5,670 Charged Off; 14.25% historical Charged Off rate.
  - Validation: 53,367 loans; 8,644 Charged Off; 16.20% historical Charged Off rate.
  - Testing: 134,804 loans; 21,024 Charged Off; 15.60% historical Charged Off rate.
- The 2013 cohort is nearly mature according to the maturity audit.
- These rates describe the selected resolved-loan cohort and are not calibrated 12-month PD estimates.
- issue_d is used for assigning periods, not as a predictor.
- The split is an initial design and will be reassessed if modelling reveals material issues.

### Documentation and Scripts
- Created docs/FEATURE_POLICY.md to record target, prediction point, feature decisions, exclusions, data limitations and evaluation design.
- Created additional audit scripts:
  - src/additional_feature_audit.py
  - src/chronological_split_audit.py
  - src/corrected_maturity_audit.py
  - src/dti_negative_investigation.py
  - src/feature_leakage_audit.py
  - src/feature_missingness_by_year.py
  - src/missingness_semantics_audit.py
  - src/missingness_target_audit.py
  - src/outcome_maturity_audit.py
  - src/outcome_timeline_analysis.py
  - src/proposed_split_audit.py
  - src/unresolved_status_audit.py
  - src/within_year_missingness_audit.py

### Day 3 Completion Notes
- Completed initial target and prediction-point policy.
- Completed feature leakage, missingness, special-value and outcome-maturity investigations.
- Documented the initial chronological evaluation design.
- Raw LendingClub data remains unchanged.
- A reproducible processed modelling dataset has not yet been created.
- No machine learning model has been trained yet.
- The initial model must not be presented as a calibrated 12-month PD model.
- CREST remains an educational and research prototype, not a production or regulatory-certified credit-risk system.

## Updated Next Steps
- Review and finalize the feature policy.
- Build a reproducible processed dataset from the raw data.
- Apply the documented target, feature and special-value rules.
- Validate the processed dataset and its chronological split.
- Train and evaluate the initial PD classification models.
- Investigate probability calibration and fixed-horizon PD limitations before making PD claims.
- Develop LGD and EAD estimation and Expected Credit Loss calculations.
- Add macroeconomic scenarios and stress testing.
- Add explainability, database storage and the Streamlit dashboard.

# Day 3 - Target Definition, Feature Policy and Evaluation Design
Date: 2026-12-22

### Prediction Point
- Defined the prediction point as loan origination, after finalized loan terms.
- This means CREST should use only information available at that point.
- Separated two planned model variants:
  - Model A (underwriting-aware): includes grade and int_rate.
  - Model B (borrower-risk-only): excludes grade and int_rate.
- Deferred sub_grade for the initial modelling version.
- issue_d is reserved for chronological splitting, not model prediction.
- Post-origination repayment, recovery, hardship and settlement information is excluded from predictors.

### Feature Leakage Audit
- Audited all 151 dataset columns.
- Classified 22 fields as initial candidate predictors.
- Classified 49 fields as excluded.
- Marked 80 fields for further review.
- Confirmed that no fields were left unclassified.
- Candidate features remain subject to final availability and quality checks.

### Missingness and Reporting-Era Investigation
- Identified 11 features with strong reporting-era missingness.
- These features are excluded from the all-years baseline because their availability changes substantially across years.
- Investigated il_util and mths_since_last_record and excluded them from the initial baseline.
- Reviewed missingness patterns in other features rather than automatically replacing missing values with zero.
- Found that missingness can represent different things, including reporting changes and potentially meaningful borrower information.

### DTI Negative Sentinel Investigation
- Investigated both records with dti = -1.
- Both records were Fully Paid.
- Decision: preserve both records, treat dti = -1 as missing in the processed dataset, and create dti_is_negative_sentinel.
- Together with the earlier dti = 999 investigation, the planned processed-data indicators are:
  - dti_is_999
  - dti_is_negative_sentinel
- The raw dataset remains unchanged.
- These interpretations remain provisional because authoritative documentation for the special values is unavailable.

### Outcome Timeline and Maturity Investigation
- Investigated issue_d, last_pymnt_d and last_credit_pull_d.
- Established that the available dates do not reliably identify the exact default event date or observation/censoring date.
- Therefore, the initial model must be described as a historical resolved-loan outcome classifier, not a fixed-horizon or calibrated 12-month PD model.
- Separated credit-policy exception statuses from unresolved loan statuses.
- Fully Paid is assigned target 0.
- Charged Off is assigned target 1.
- Credit-policy exceptions, Current, Late, In Grace Period, Default and missing-status records are excluded from the initial modelling cohort.
- The 40 Default records remain excluded pending a defensible target definition.
- Identified resolved-loan selection bias: recent and longer-term loans may be less likely to have reached a final outcome.

### Initial Chronological Evaluation Design
- Audited a proposed chronological split using issue year:
  - Training: 2007-2011.
  - Validation: 2012.
  - Testing: 2013.
- Proposed split results:
  - Training: 39,786 loans; 5,670 Charged Off; 14.25% historical Charged Off rate.
  - Validation: 53,367 loans; 8,644 Charged Off; 16.20% historical Charged Off rate.
  - Testing: 134,804 loans; 21,024 Charged Off; 15.60% historical Charged Off rate.
- The 2013 cohort is nearly mature according to the maturity audit.
- These rates describe the selected resolved-loan cohort and are not calibrated 12-month PD estimates.
- issue_d is used for assigning periods, not as a predictor.
- The split is an initial design and will be reassessed if modelling reveals material issues.

### Documentation and Scripts
- Created docs/FEATURE_POLICY.md to record target, prediction point, feature decisions, exclusions, data limitations and evaluation design.
- Created additional audit scripts:
  - src/additional_feature_audit.py
  - src/chronological_split_audit.py
  - src/corrected_maturity_audit.py
  - src/dti_negative_investigation.py
  - src/feature_leakage_audit.py
  - src/feature_missingness_by_year.py
  - src/missingness_semantics_audit.py
  - src/missingness_target_audit.py
  - src/outcome_maturity_audit.py
  - src/outcome_timeline_analysis.py
  - src/proposed_split_audit.py
  - src/unresolved_status_audit.py
  - src/within_year_missingness_audit.py

### Day 3 Completion Notes
- Completed initial target and prediction-point policy.
- Completed feature leakage, missingness, special-value and outcome-maturity investigations.
- Documented the initial chronological evaluation design.
- Raw LendingClub data remains unchanged.
- A reproducible processed modelling dataset has not yet been created.
- No machine learning model has been trained yet.
- The initial model must not be presented as a calibrated 12-month PD model.
- CREST remains an educational and research prototype, not a production or regulatory-certified credit-risk system.

## Updated Next Steps
- Review and finalize the feature policy.
- Build a reproducible processed dataset from the raw data.
- Apply the documented target, feature and special-value rules.
- Validate the processed dataset and its chronological split.
- Train and evaluate the initial PD classification models.
- Investigate probability calibration and fixed-horizon PD limitations before making PD claims.
- Develop LGD and EAD estimation and Expected Credit Loss calculations.
- Add macroeconomic scenarios and stress testing.
- Add explainability, database storage and the Streamlit dashboard.

# Day 4 — Reproducible Dataset Preparation

**Date:** 24 December 2026

### Objective
Create and validate a reproducible modelling dataset using the documented feature, target, data-quality and chronological evaluation policies.

### Implementation
- Created `src/prepare_dataset.py`.
- Read the raw LendingClub CSV in chunks of 100,000 records to manage memory.
- Loaded only the required columns instead of all 151 original columns.
- Preserved the original raw dataset unchanged.
- Retained only Fully Paid and Charged Off loans.
- Created binary target:
  - Fully Paid = 0
  - Charged Off = 1
- Parsed `issue_d` and extracted `issue_year`.
- Assigned chronological evaluation categories:
  - Train: 2007–2011
  - Validation: 2012
  - Test: 2013
  - Out of primary evaluation: 2014–2018
- Converted DTI values of 999 and -1 to missing values.
- Created `dti_is_999` and `dti_is_negative_sentinel` indicators.
- Preserved missing values for future preprocessing rather than performing premature imputation.

### Processed Dataset
- Output: `data/processed/crest_modeling_dataset.csv`
- Total eligible records: 1,345,310
- Fully Paid: 1,076,751
- Charged Off: 268,559
- Historical Charged Off fraction: 19.96%
- Total columns: 30
  - 22 candidate predictors
  - 6 identifier, target and evaluation metadata columns
  - 2 DTI special-value indicators

### Evaluation Split Counts
- Train: 39,786
- Validation: 53,367
- Test: 134,804
- Out of primary evaluation: 1,117,353

### Data Validation
- Processed row count matches the eligible cohort from previous audits.
- All loan IDs are unique.
- No duplicate loan IDs found.
- Target mapping errors: 0.
- DTI = 999 indicators: 38.
- DTI = -1 indicators: 2.
- Remaining DTI sentinel values: 0.
- All four evaluation split counts match the previous split audit.
- All 30 expected columns are present.
- Processed CSV is excluded from Git through `.gitignore`.

### Important Limitations
- The modelling cohort contains only resolved Fully Paid and Charged Off loans.
- The historical Charged Off fraction is not a calibrated 12-month PD.
- The 2014–2018 records are retained for potential exploratory work but excluded from primary evaluation.
- Missing-value imputation and categorical encoding have not yet been performed.
- No machine learning model has been trained yet.

### Day 4 Completion
- Completed reproducible dataset preparation.
- Completed initial integrity and target validation.
- Raw data remains unchanged.
- Processed data remains local and excluded from Git.

### Next Steps
- Review missingness and data types in the processed dataset.
- Build preprocessing pipelines fitted on training data only.
- Handle missing numerical and categorical values.
- Encode categorical features.
- Train baseline and gradient-boosting PD classification models.
- Evaluate model performance and probability calibration.


---

# Day 5 — PD Model Training (2026-12-26)

### Training Data Audit
- Audited missing values and categorical values in the training cohort.
- Training records: 39,786.
- Missing emp_length: 1,078 (2.71%).
- Missing revol_util: 50 (0.13%).
- Excluded application_type because it had only one training category: Individual.

### Preprocessing
- Built preprocessing pipelines using scikit-learn.
- Numerical missing values: median imputation.
- Categorical missing values: most-frequent imputation.
- Categorical encoding: OneHotEncoder.
- Logistic Regression uses numerical scaling.
- Tree-based models do not use numerical scaling.
- Preprocessing is fitted on training data only.

### Models Trained
- Logistic Regression.
- LightGBM.
- XGBoost.
- Model A: includes grade and interest rate.
- Model B: excludes grade and interest rate.
- Six model pipelines trained across both feature sets.

### Initial Results
- Best validation ROC-AUC: approximately 0.6781 (Model A XGBoost).
- Model A Logistic Regression validation ROC-AUC: 0.6772.
- Model A LightGBM validation ROC-AUC: 0.6746.
- Tree models showed larger training-validation performance gaps than Logistic Regression.

### Implementation
- Created `src/train_pd_models.py`.
- Saved trained models and initial comparison metrics under `models/pd_models/`.
- Generated model artifacts are excluded from Git.

### Day 5 Completion
- Completed preprocessing and initial PD model training.
- No test-set evaluation performed.

# Day 6 — PD Model Evaluation and Calibration Assessment (2026-12-26)

### Evaluation
- Created `src/evaluate_pd_models.py`.
- Evaluated all six trained pipelines on the validation cohort.
- Calculated ROC-AUC, PR-AUC, log loss, Brier score, precision, recall, F1 and confusion matrix values.
- Compared classification thresholds: 0.20, 0.30, 0.40, 0.50 and 0.60.
- Generated 10-bin quantile calibration curves.

### Key Findings
- Model A Logistic Regression validation ROC-AUC: 0.6772.
- Model A Logistic Regression PR-AUC: 0.2860.
- Model A Logistic Regression Brier score: 0.1281.
- Model A Logistic Regression log loss: 0.4158.
- Model A XGBoost achieved validation ROC-AUC of approximately 0.6781.
- Logistic Regression had the lowest validation log loss and Brier score among the evaluated models.
- The default 0.50 threshold produced very low recall.
- Lower thresholds improved recall but increased false positives.

### Provisional Model Selection
- Model A Logistic Regression selected as the provisional primary candidate.
- Model A XGBoost retained as a challenger.
- No operational classification threshold selected.
- Calibration curves were assessed, but no calibration transformation was fitted.

### Documentation and Outputs
- Created `src/evaluate_pd_models.py`.
- Created `docs/PD_MODEL_EVALUATION.md`.
- Generated validation metrics, threshold comparisons and calibration curves under `models/pd_models/evaluation/`.

### Important Limitations
- The target represents historical Fully Paid versus Charged Off outcomes.
- The resolved-loan cohort has selection bias.
- The model does not produce a calibrated fixed-horizon 12-month PD.
- The test cohort has not yet been used.
- No IFRS 9 or Basel regulatory validation has been performed.

### Day 6 Completion
- Completed validation-based model comparison and calibration assessment.
- Documented provisional model selection and limitations.

# Day 7 — LGD and EAD Proxy Estimation (2026-12-26)

### Data Investigation
- Inspected recovery, repayment, settlement and outstanding-balance fields in the raw LendingClub dataset.
- Analysed 268,559 Charged Off loans.
- Found that `out_prncp` and `out_prncp_inv` were zero for all resolved loans in the investigated cohort.
- Settlement information was available for only a subset of charged-off loans.
- Settlement amounts were not added to recoveries because possible overlap could cause double counting.

### EAD Proxy Methodology
- Defined historical remaining-principal proxy:

  `EAD_proxy = funded_amnt - total_rec_prncp`

- Identified 268,537 records with positive EAD proxy.
- Excluded 22 records with zero EAD proxy from LGD ratio calculations.
- No negative EAD proxy records were found.

### Net Recovery and LGD Proxy
- Defined net recoveries:

  `NetRecoveries = recoveries - collection_recovery_fee`

- Defined bounded LGD proxy:

  `LGD_proxy = max(0, min(1, 1 - NetRecoveries / EAD_proxy))`

- 82 positive-EAD records had net recoveries greater than EAD proxy and were capped at zero LGD.
- Four additional recovery-exceeds-EAD exceptions had zero EAD proxy and were excluded.

### Results
- Total charged-off records: 268,559.
- Valid EAD proxy records: 268,537.
- Total EAD proxy: $2,999,584,427.15.
- Total loss proxy: $2,728,964,862.55.
- Portfolio-weighted LGD proxy: 90.9781%.
- Mean loan-level LGD proxy: 90.8634%.
- Median loan-level LGD proxy: 91.5424%.

### Validation
- All 268,559 loan IDs were unique.
- No duplicate IDs.
- No missing LGD values among valid EAD records.
- No LGD values below zero or above one.
- Recalculated portfolio-weighted LGD matched the reported value.

### Implementation and Documentation
- Created `src/estimate_lgd_ead.py`.
- Created `docs/LGD_EAD_METHODOLOGY.md`.
- Generated loan-level estimates and summary outputs under `models/lgd_ead/`.
- Generated model outputs remain excluded from Git.

### Important Limitations
- EAD is a historical proxy, not verified exposure at the exact default date.
- Recovery cash-flow timing and discounting have not been established.
- Settlement amounts are excluded due to possible overlap with recoveries.
- The analysis is restricted to resolved charged-off loans.
- The LGD proxy is not a forward-looking IFRS 9 or Basel regulatory LGD estimate.

### Day 7 Completion
- Completed the historical LGD/EAD proxy estimation pipeline.
- Validated the saved loan-level results.
- Documented methodology, findings and limitations.

### Next Steps
- Integrate PD, LGD and EAD into an indicative ECL calculation.
- Investigate historical macroeconomic variables and scenario adjustments.
- Keep all ECL outputs clearly labelled as educational estimates rather than regulatory-compliant figures.
