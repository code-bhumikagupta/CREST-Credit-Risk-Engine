
from pathlib import Path
import pandas as pd

DATA_PATH = Path("data/raw/accepted_2007_to_2018Q4.csv.gz")

columns = [
    "id",
    "loan_status",
    "loan_amnt",
    "funded_amnt",
    "issue_d",
    "total_pymnt",
    "recoveries",
    "out_prncp",
    "last_pymnt_d",
    "last_pymnt_amnt",
]

special_statuses = [
    "Default",
    "Does not meet the credit policy. Status:Fully Paid",
    "Does not meet the credit policy. Status:Charged Off",
]

print("CREST - Special Loan Status Investigation")
print("-" * 50)

results = []

for chunk in pd.read_csv(
    DATA_PATH,
    compression="gzip",
    usecols=columns,
    dtype={"id": "string"},
    chunksize=100_000
):
    selected = chunk[chunk["loan_status"].isin(special_statuses)]
    if not selected.empty:
        results.append(selected)

special_loans = pd.concat(results, ignore_index=True)

print("\nRecords by special status:")
print(special_loans["loan_status"].value_counts().to_string())

print("\nSample records:")
print(special_loans.groupby("loan_status", group_keys=False).head(3).to_string(index=False))

print("\nMissing values in selected fields:")
print(special_loans.isnull().sum().to_string())

print("\nInvestigation completed.")


