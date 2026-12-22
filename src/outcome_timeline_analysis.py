from pathlib import Path
import pandas as pd

DATA_PATH = Path("data/raw/accepted_2007_to_2018Q4.csv.gz")

COLUMNS = [
    "loan_status",
    "issue_d",
    "last_pymnt_d",
    "last_credit_pull_d",
    "term"
]

statuses = [
    "Fully Paid",
    "Charged Off",
    "Current",
    "Late (31-120 days)",
    "In Grace Period",
    "Late (16-30 days)"
]

results = []

print("CREST - LOAN OUTCOME TIMELINE INVESTIGATION")
print("=" * 60)

for chunk in pd.read_csv(
    DATA_PATH,
    compression="gzip",
    usecols=COLUMNS,
    chunksize=100_000
):
    data = chunk[chunk["loan_status"].isin(statuses)].copy()

    for col in ["issue_d", "last_pymnt_d", "last_credit_pull_d"]:
        data[col] = pd.to_datetime(
            data[col],
            format="%b-%Y",
            errors="coerce"
        )

    results.append(data)

data = pd.concat(results, ignore_index=True)

print("\nRECORDS BY LOAN STATUS")
print("-" * 60)
print(data["loan_status"].value_counts().to_string())

print("\nDATE COVERAGE BY LOAN STATUS")
print("-" * 60)

for status, group in data.groupby("loan_status"):
    print(f"\n{status}")
    print("Records:", f"{len(group):,}")

    for col in ["issue_d", "last_pymnt_d", "last_credit_pull_d"]:
        dates = group[col].dropna()

        print(
            f"{col}: "
            f"missing={group[col].isna().sum():,}, "
            f"earliest={dates.min()}, "
            f"latest={dates.max()}"
        )

print("\nLOAN TERM DISTRIBUTION")
print("-" * 60)
print(
    data.groupby(["loan_status", "term"])
    .size()
    .unstack(fill_value=0)
    .to_string()
)

print("\nDATE INVESTIGATION COMPLETED.")
print("Raw dataset unchanged.")
