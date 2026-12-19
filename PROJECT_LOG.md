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
