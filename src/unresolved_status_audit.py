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

    unresolved = chunk[
        ~chunk["loan_status"].isin(["Fully Paid", "Charged Off"])
    ]

    summary = unresolved.groupby(
        ["issue_year", "term", "loan_status"]
    ).size()

    frames.append(summary)

result = pd.concat(frames).groupby(level=[0, 1, 2]).sum()

print("\nCREST - UNRESOLVED STATUS INVESTIGATION")
print("=" * 100)

print(result.to_string())

print("\nInvestigation complete. No dataset changes made.")
