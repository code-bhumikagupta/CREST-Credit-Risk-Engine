import pandas as pd

DATA_PATH = "data/raw/accepted_2007_to_2018Q4.csv.gz"

FEATURES = [
    "mths_since_last_record",
    "mths_since_recent_bc_dlq",
    "mths_since_last_major_derog",
    "mths_since_recent_revol_delinq",
    "il_util",
    "mths_since_rcnt_il",
    "inq_last_12m",
    "inq_fi",
    "max_bal_bc",
    "open_acc_6m",
    "open_il_12m",
    "open_il_24m",
    "open_rv_12m",
    "open_rv_24m",
    "total_bal_il",
    "total_cu_tl",
    "open_act_il",
    "mths_since_last_delinq",
]

TARGET_STATUSES = ["Fully Paid", "Charged Off"]

year_counts = {}
year_missing = {}

print("\nCREST - FEATURE MISSINGNESS BY ISSUE YEAR")
print("=" * 80)

for chunk in pd.read_csv(
    DATA_PATH,
    compression="gzip",
    usecols=FEATURES + ["loan_status", "issue_d"],
    chunksize=100_000,
    low_memory=False
):
    chunk = chunk[chunk["loan_status"].isin(TARGET_STATUSES)].copy()

    if chunk.empty:
        continue

    dates = pd.to_datetime(
        chunk["issue_d"],
        format="%b-%Y",
        errors="coerce"
    )

    chunk["issue_year"] = dates.dt.year
    chunk = chunk.dropna(subset=["issue_year"])
    chunk["issue_year"] = chunk["issue_year"].astype(int)

    for year, group in chunk.groupby("issue_year"):
        year_counts[year] = year_counts.get(year, 0) + len(group)

        missing = group[FEATURES].isna().sum()

        if year not in year_missing:
            year_missing[year] = missing
        else:
            year_missing[year] += missing

print("\nLOAN COUNTS BY ISSUE YEAR")
print("-" * 80)

for year in sorted(year_counts):
    print(f"{year}: {year_counts[year]:,}")

print("\nMISSINGNESS PERCENTAGE BY FEATURE AND YEAR")
print("-" * 80)

for feature in FEATURES:
    print(f"\n{feature}")

    for year in sorted(year_counts):
        percentage = (
            year_missing[year][feature] / year_counts[year] * 100
        )
        print(f"  {year}: {percentage:.2f}%")

print("\nAudit complete. No dataset changes made.")
