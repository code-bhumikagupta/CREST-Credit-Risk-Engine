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

    chunk["resolved"] = chunk["loan_status"].isin(
        ["Fully Paid", "Charged Off"]
    )

    summary = chunk.groupby(
        ["issue_year", "term"]
    ).agg(
        total_loans=("loan_status", "size"),
        resolved_loans=("resolved", "sum"),
    )

    frames.append(summary)

result = pd.concat(frames).groupby(level=[0, 1]).sum()

result["unresolved_or_other"] = (
    result["total_loans"] - result["resolved_loans"]
)

result["resolved_pct"] = (
    result["resolved_loans"] / result["total_loans"] * 100
)

result["unresolved_pct"] = (
    result["unresolved_or_other"] / result["total_loans"] * 100
)

print("\nCREST - LOAN OUTCOME MATURITY AUDIT")
print("=" * 100)

print(result.round(2).to_string())

print("\nAudit complete. No dataset changes made.")
