from pathlib import Path
import pandas as pd

DATA_PATH = Path("data/raw/accepted_2007_to_2018Q4.csv.gz")

NUMERIC = [
    "loan_amnt", "funded_amnt", "int_rate", "installment",
    "annual_inc", "dti", "delinq_2yrs", "fico_range_low",
    "fico_range_high", "inq_last_6mths", "open_acc",
    "pub_rec", "revol_bal", "revol_util", "total_acc"
]

CATEGORICAL = [
    "term", "grade", "emp_length", "home_ownership",
    "verification_status", "purpose", "application_type"
]

COLUMNS = ["loan_status", "issue_d"] + NUMERIC + CATEGORICAL

stats = {
    col: {"min": float("inf"), "max": float("-inf"),
          "sum": 0.0, "count": 0}
    for col in NUMERIC
}

category_counts = {
    col: {} for col in CATEGORICAL
}

missing_by_status = {
    "Fully Paid": {},
    "Charged Off": {}
}

issue_dates = []

print("CREST - Feature Quality Analysis")
print("=" * 55)

for chunk_number, chunk in enumerate(
    pd.read_csv(
        DATA_PATH,
        compression="gzip",
        usecols=COLUMNS,
        chunksize=100_000
    ),
    start=1
):
    data = chunk[
        chunk["loan_status"].isin(["Fully Paid", "Charged Off"])
    ].copy()

    if data.empty:
        continue

    # Missing values by target class
    for status in ["Fully Paid", "Charged Off"]:
        subset = data[data["loan_status"] == status]

        for col in COLUMNS:
            count = int(subset[col].isna().sum())
            missing_by_status[status][col] = (
                missing_by_status[status].get(col, 0) + count
            )

    # Numeric feature analysis
    for col in NUMERIC:
        values = data[col].astype("string").str.replace(
            "%", "", regex=False
        )
        values = pd.to_numeric(values, errors="coerce").dropna()

        if not values.empty:
            stats[col]["min"] = min(
                stats[col]["min"], float(values.min())
            )
            stats[col]["max"] = max(
                stats[col]["max"], float(values.max())
            )
            stats[col]["sum"] += float(values.sum())
            stats[col]["count"] += len(values)

    # Categorical value distributions
    for col in CATEGORICAL:
        counts = data[col].fillna("<MISSING>").value_counts()

        for value, count in counts.items():
            category_counts[col][str(value)] = (
                category_counts[col].get(str(value), 0)
                + int(count)
            )

    # Issue date analysis
    dates = pd.to_datetime(
        data["issue_d"], format="%b-%Y", errors="coerce"
    ).dropna()

    if not dates.empty:
        issue_dates.extend([dates.min(), dates.max()])

    print(f"Processed chunk {chunk_number}", end="\r")

print("\n\nNUMERIC FEATURE RANGES")
print("-" * 55)

for col, values in stats.items():
    if values["count"]:
        mean = values["sum"] / values["count"]
        print(
            f"{col:<22} min={values['min']:>12.2f} "
            f"max={values['max']:>12.2f} "
            f"mean={mean:>12.2f}"
        )

print("\nMISSING VALUES BY TARGET")
print("-" * 55)

for status, columns in missing_by_status.items():
    print(f"\n{status}:")
    for col, count in columns.items():
        if count:
            print(f"  {col:<25} {count:,}")

print("\nCATEGORICAL FEATURE VALUES")
print("-" * 55)

for col, counts in category_counts.items():
    print(f"\n{col}:")
    for value, count in sorted(
        counts.items(), key=lambda item: item[1], reverse=True
    ):
        print(f"  {value:<35} {count:>12,}")

print("\nISSUE DATE RANGE")
print("-" * 55)

if issue_dates:
    print(f"Earliest issue date: {min(issue_dates):%B %Y}")
    print(f"Latest issue date:   {max(issue_dates):%B %Y}")

print("\nFeature analysis completed.")
