from pathlib import Path
import pandas as pd
import sqlite3
import tempfile
import os

DATA_PATH = Path("data/raw/accepted_2007_to_2018Q4.csv.gz")

TARGET_STATUSES = ["Fully Paid", "Charged Off"]

FEATURES = [
    "loan_amnt", "funded_amnt", "term", "int_rate",
    "installment", "grade", "emp_length", "home_ownership",
    "annual_inc", "verification_status", "issue_d", "dti",
    "delinq_2yrs", "fico_range_low", "fico_range_high",
    "inq_last_6mths", "open_acc", "pub_rec", "revol_bal",
    "revol_util", "total_acc", "purpose", "application_type"
]

COLUMNS = ["id", "loan_status"] + FEATURES

print("CREST - PD Dataset Quality Audit")
print("=" * 55)

if not DATA_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

temp_file = tempfile.NamedTemporaryFile(
    suffix=".sqlite3", delete=False
)
temp_db = temp_file.name
temp_file.close()

connection = sqlite3.connect(temp_db)
connection.execute("PRAGMA journal_mode = OFF")
connection.execute("PRAGMA synchronous = OFF")
connection.execute(
    "CREATE TABLE seen_ids (id TEXT PRIMARY KEY)"
)

total_records = 0
status_counts = {}
missing_counts = {column: 0 for column in FEATURES}
invalid_loan_amounts = 0

try:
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
        counts = chunk["loan_status"].value_counts()

        for status, count in counts.items():
            status_counts[status] = (
                status_counts.get(status, 0) + int(count)
            )

        eligible = chunk[
            chunk["loan_status"].isin(TARGET_STATUSES)
        ]

        if eligible.empty:
            continue

        total_records += len(eligible)

        for column in FEATURES:
            missing_counts[column] += int(
                eligible[column].isna().sum()
            )

        invalid_loan_amounts += int(
            (
                eligible["loan_amnt"].isna()
                | (eligible["loan_amnt"] <= 0)
            ).sum()
        )

        ids = [
            (value,)
            for value in eligible["id"].dropna().tolist()
        ]

        connection.executemany(
            "INSERT OR IGNORE INTO seen_ids (id) VALUES (?)",
            ids
        )

        print(
            f"Processed chunk {chunk_number} | "
            f"Eligible records: {total_records:,}",
            end="\r"
        )

    connection.commit()

    unique_ids = connection.execute(
        "SELECT COUNT(*) FROM seen_ids"
    ).fetchone()[0]

    duplicate_ids = total_records - unique_ids

    print("\n\nORIGINAL LOAN STATUS DISTRIBUTION")
    print("-" * 55)

    for status, count in sorted(
        status_counts.items(),
        key=lambda item: item[1],
        reverse=True
    ):
        print(f"{status:<55} {count:>12,}")

    print("\nELIGIBLE DATASET AUDIT")
    print("-" * 55)
    print(f"Eligible records:       {total_records:,}")
    print(f"Unique loan IDs:        {unique_ids:,}")
    print(f"Duplicate loan IDs:     {duplicate_ids:,}")
    print(f"Invalid loan amounts:   {invalid_loan_amounts:,}")

    print("\nMISSING VALUES BY FEATURE")
    print("-" * 55)

    for column, count in sorted(
        missing_counts.items(),
        key=lambda item: item[1],
        reverse=True
    ):
        percentage = (
            count / total_records * 100
            if total_records else 0
        )
        print(
            f"{column:<25} {count:>10,} "
            f"({percentage:>6.2f}%)"
        )

    print("\nData-quality audit completed.")

finally:
    connection.close()
    if os.path.exists(temp_db):
        os.remove(temp_db)
