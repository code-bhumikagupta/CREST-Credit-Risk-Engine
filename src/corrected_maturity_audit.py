import pandas as pd

DATA_PATH = "data/raw/accepted_2007_to_2018Q4.csv.gz"

columns = ["issue_d", "loan_status", "term"]
frames = []

for chunk in pd.read_csv(
    DATA_PATH,
    compression="gzip",
    usecols=columns,
    chunksize=100_000,
    low_memory=False,
):
    chunk["issue_year"] = pd.to_datetime(
        chunk["issue_d"], format="%b-%Y"
    ).dt.year

    status = chunk["loan_status"]

    chunk["cohort"] = "Unresolved_or_other"

    chunk.loc[
        status.isin(["Fully Paid", "Charged Off"]),
        "cohort"
    ] = "Standard_resolved"

    chunk.loc[
        status.str.startswith(
            "Does not meet the credit policy",
            na=False
        ),
        "cohort"
    ] = "Credit_policy_exception"

    summary = chunk.groupby(
        ["issue_year", "term", "cohort"]
    ).size().unstack(fill_value=0)

    frames.append(summary)

result = pd.concat(frames).groupby(level=[0, 1]).sum()

for column in [
    "Standard_resolved",
    "Credit_policy_exception",
    "Unresolved_or_other",
]:
    if column not in result.columns:
        result[column] = 0

result["total"] = result[
    [
        "Standard_resolved",
        "Credit_policy_exception",
        "Unresolved_or_other",
    ]
].sum(axis=1)

for column in [
    "Standard_resolved",
    "Credit_policy_exception",
    "Unresolved_or_other",
]:
    result[column + "_pct"] = (
        result[column] / result["total"] * 100
    )

print("\nCREST - CORRECTED COHORT MATURITY AUDIT")
print("=" * 115)

print(result.round(2).to_string())

print("\nAudit complete. No dataset changes made.")
