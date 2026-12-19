from pathlib import Path
import pandas as pd

DATA_PATH = Path("data/raw/accepted_2007_to_2018Q4.csv.gz")

COLUMNS = [
    "loan_status", "id", "annual_inc", "dti",
    "revol_util", "open_acc", "pub_rec",
    "revol_bal", "fico_range_low", "fico_range_high"
]

checks = {
    "annual_inc = 0": 0,
    "annual_inc > 1,000,000": 0,
    "dti = -1": 0,
    "dti = 999": 0,
    "dti > 100": 0,
    "revol_util > 100": 0,
    "open_acc = 0": 0,
    "pub_rec > 10": 0,
    "revol_bal > 500,000": 0,
    "fico_high - fico_low != 4": 0,
}

examples = {key: [] for key in checks}

print("CREST - Suspicious Value Investigation")
print("=" * 60)

for chunk_number, chunk in enumerate(
    pd.read_csv(
        DATA_PATH,
        compression="gzip",
        usecols=COLUMNS,
        dtype={"id": "string"},
        chunksize=100_000
    ),
    start=1
):
    data = chunk[
        chunk["loan_status"].isin(["Fully Paid", "Charged Off"])
    ].copy()

    if data.empty:
        continue

    numeric_cols = [
        "annual_inc", "dti", "revol_util", "open_acc",
        "pub_rec", "revol_bal", "fico_range_low",
        "fico_range_high"
    ]

    for col in numeric_cols:
        data[col] = pd.to_numeric(data[col], errors="coerce")

    conditions = {
        "annual_inc = 0": data["annual_inc"] == 0,
        "annual_inc > 1,000,000": data["annual_inc"] > 1_000_000,
        "dti = -1": data["dti"] == -1,
        "dti = 999": data["dti"] == 999,
        "dti > 100": data["dti"] > 100,
        "revol_util > 100": data["revol_util"] > 100,
        "open_acc = 0": data["open_acc"] == 0,
        "pub_rec > 10": data["pub_rec"] > 10,
        "revol_bal > 500,000": data["revol_bal"] > 500_000,
        "fico_high - fico_low != 4": (
            data["fico_range_high"] - data["fico_range_low"] != 4
        ),
    }

    for label, condition in conditions.items():
        checks[label] += int(condition.sum())

        if len(examples[label]) < 5:
            selected = data.loc[
                condition,
                ["id", "loan_status"] + numeric_cols
            ].head(5 - len(examples[label]))

            examples[label].extend(
                selected.to_dict("records")
            )

    print(f"Processed chunk {chunk_number}", end="\r")

print("\n\nSUSPICIOUS VALUE COUNTS")
print("-" * 60)

for label, count in checks.items():
    print(f"{label:<35} {count:>12,}")

print("\nSAMPLE RECORDS FOR INVESTIGATION")
print("-" * 60)

for label, records in examples.items():
    print(f"\n{label}:")
    if records:
        for record in records:
            print(record)
    else:
        print("No examples found.")

print("\nInvestigation completed. No data was modified.")
