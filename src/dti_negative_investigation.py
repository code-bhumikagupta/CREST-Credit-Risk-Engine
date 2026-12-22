import pandas as pd

DATA_PATH = "data/raw/accepted_2007_to_2018Q4.csv.gz"

columns = [
    "id",
    "loan_amnt",
    "funded_amnt",
    "annual_inc",
    "issue_d",
    "loan_status",
    "dti",
    "delinq_2yrs",
    "fico_range_low",
    "fico_range_high",
    "grade",
    "int_rate",
]

print("\nCREST - NEGATIVE DTI INVESTIGATION")
print("=" * 100)

matches = []

for chunk in pd.read_csv(
    DATA_PATH,
    compression="gzip",
    usecols=columns,
    chunksize=100_000,
    low_memory=False,
):
    eligible = chunk["loan_status"].isin(["Fully Paid", "Charged Off"])
    matches.append(chunk.loc[eligible & (chunk["dti"] == -1)])

result = pd.concat(matches, ignore_index=True)

print(f"\nRecords with DTI = -1: {len(result)}")
print("\nFull record details:")
print(result.to_string(index=False))

print("\nInvestigation complete. No dataset changes made.")
