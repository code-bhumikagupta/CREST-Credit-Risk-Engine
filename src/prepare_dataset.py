from pathlib import Path

import numpy as np
import pandas as pd


# --------------------------------------------------
# 1. File paths and processing settings
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_FILE = PROJECT_ROOT / "data" / "raw" / "accepted_2007_to_2018Q4.csv.gz"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "crest_modeling_dataset.csv"

CHUNK_SIZE = 100_000


# --------------------------------------------------
# 2. Approved candidate predictors
# --------------------------------------------------

FEATURES = [
    "loan_amnt",
    "funded_amnt",
    "term",
    "int_rate",
    "installment",
    "grade",
    "emp_length",
    "home_ownership",
    "annual_inc",
    "verification_status",
    "dti",
    "delinq_2yrs",
    "fico_range_low",
    "fico_range_high",
    "inq_last_6mths",
    "open_acc",
    "pub_rec",
    "revol_bal",
    "revol_util",
    "total_acc",
    "purpose",
    "application_type",
]

# Metadata and target columns needed for preparation.
REQUIRED_COLUMNS = [
    "id",
    "loan_status",
    "issue_d",
] + FEATURES


# --------------------------------------------------
# 3. Assign chronological evaluation periods
# --------------------------------------------------

def assign_split(year):
    if 2007 <= year <= 2011:
        return "train"
    elif year == 2012:
        return "validation"
    elif year == 2013:
        return "test"
    elif 2014 <= year <= 2018:
        return "out_of_primary_evaluation"
    else:
        return "outside_defined_period"


# --------------------------------------------------
# 4. Prepare one chunk
# --------------------------------------------------

def prepare_chunk(chunk):

    # Keep only final historical outcomes.
    chunk["loan_status"] = chunk["loan_status"].astype("string").str.strip()

    eligible = chunk[
        chunk["loan_status"].isin(["Fully Paid", "Charged Off"])
    ].copy()

    if eligible.empty:
        return eligible

    # Create binary target.
    eligible["default"] = (
        eligible["loan_status"] == "Charged Off"
    ).astype("int8")

    # Convert DTI to numeric.
    eligible["dti"] = pd.to_numeric(
        eligible["dti"],
        errors="coerce"
    )

    # Create indicators before replacing special values.
    eligible["dti_is_999"] = (
        eligible["dti"] == 999
    ).astype("int8")

    eligible["dti_is_negative_sentinel"] = (
        eligible["dti"] == -1
    ).astype("int8")

    # Replace special values with missing values.
    eligible.loc[
        eligible["dti"].isin([999, -1]),
        "dti"
    ] = np.nan

    # Parse issue date and extract year.
    eligible["issue_d"] = pd.to_datetime(
        eligible["issue_d"],
        format="%b-%Y",
        errors="coerce"
    )

    if eligible["issue_d"].isna().any():
        raise ValueError(
            "Missing or invalid issue_d found in eligible records."
        )

    eligible["issue_year"] = eligible["issue_d"].dt.year

    # Assign evaluation split.
    eligible["evaluation_split"] = (
        eligible["issue_year"].map(assign_split)
    )

    if eligible["evaluation_split"].eq(
        "outside_defined_period"
    ).any():
        raise ValueError(
            "An eligible loan has an issue year outside 2007-2018."
        )

    # Keep identifier, metadata, target, indicators and predictors.
    output_columns = [
        "id",
        "loan_status",
        "default",
        "issue_d",
        "issue_year",
        "evaluation_split",
    ] + FEATURES + [
        "dti_is_999",
        "dti_is_negative_sentinel",
    ]

    return eligible[output_columns]


# --------------------------------------------------
# 5. Process the complete raw dataset in chunks
# --------------------------------------------------

def main():

    if not RAW_FILE.exists():
        raise FileNotFoundError(
            f"Raw dataset not found: {RAW_FILE}"
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if OUTPUT_FILE.exists():
        OUTPUT_FILE.unlink()

    total_rows = 0
    eligible_rows = 0
    charged_off_rows = 0
    fully_paid_rows = 0
    dti_999_rows = 0
    dti_negative_rows = 0

    split_counts = {
        "train": 0,
        "validation": 0,
        "test": 0,
        "out_of_primary_evaluation": 0,
    }

    first_chunk = True

    print("CREST - DATASET PREPARATION")
    print("=" * 60)
    print(f"Input:  {RAW_FILE}")
    print(f"Output: {OUTPUT_FILE}")
    print(f"Chunk size: {CHUNK_SIZE:,}")
    print("\nProcessing dataset...\n")

    reader = pd.read_csv(
        RAW_FILE,
        usecols=REQUIRED_COLUMNS,
        chunksize=CHUNK_SIZE,
        low_memory=False,
        dtype={"id": "string"},
    )

    for chunk_number, chunk in enumerate(reader, start=1):

        total_rows += len(chunk)

        prepared = prepare_chunk(chunk)

        if prepared.empty:
            continue

        # Update counts.
        eligible_rows += len(prepared)

        charged_off_rows += int(
            prepared["default"].sum()
        )

        fully_paid_rows += int(
            (prepared["default"] == 0).sum()
        )

        dti_999_rows += int(
            prepared["dti_is_999"].sum()
        )

        dti_negative_rows += int(
            prepared["dti_is_negative_sentinel"].sum()
        )

        counts = prepared["evaluation_split"].value_counts()

        for split_name, count in counts.items():
            split_counts[split_name] += int(count)

        # Write the first chunk, then append subsequent chunks.
        prepared.to_csv(
            OUTPUT_FILE,
            index=False,
            mode="w" if first_chunk else "a",
            header=first_chunk,
        )

        first_chunk = False

        print(
            f"Processed chunk {chunk_number}: "
            f"{total_rows:,} raw rows scanned, "
            f"{eligible_rows:,} eligible loans retained"
        )

    if eligible_rows == 0:
        raise ValueError("No eligible loans were found.")

    # Final summary.
    print("\n" + "=" * 60)
    print("DATASET PREPARATION COMPLETE")
    print("=" * 60)

    print(f"Raw rows scanned:       {total_rows:,}")
    print(f"Eligible loans:         {eligible_rows:,}")
    print(f"Fully Paid:             {fully_paid_rows:,}")
    print(f"Charged Off:            {charged_off_rows:,}")

    print(
        f"Charged-off rate:       "
        f"{charged_off_rows / eligible_rows * 100:.2f}%"
    )

    print("\nDTI SPECIAL VALUES")
    print("-" * 60)
    print(f"DTI = 999:              {dti_999_rows:,}")
    print(f"DTI = -1:               {dti_negative_rows:,}")

    print("\nEVALUATION SPLITS")
    print("-" * 60)

    for split_name, count in split_counts.items():
        print(f"{split_name:30s} {count:>12,}")

    print("\nOUTPUT")
    print("-" * 60)
    print(f"Saved to: {OUTPUT_FILE}")
    print(f"File size: {OUTPUT_FILE.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
