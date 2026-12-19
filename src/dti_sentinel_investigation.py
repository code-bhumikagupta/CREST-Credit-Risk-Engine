from pathlib import Path
import pandas as pd

DATA_PATH = Path("data/raw/accepted_2007_to_2018Q4.csv.gz")

columns = [
    "loan_status",
    "annual_inc",
    "loan_amnt",
    "funded_amnt",
    "dti",
    "issue_d"
]

matches = []

for chunk in pd.read_csv(
    DATA_PATH,
    compression="gzip",
    usecols=columns,
    chunksize=100_000
):
    eligible = chunk[
        chunk["loan_status"].isin(["Fully Paid", "Charged Off"])
    ]

    suspicious = eligible[eligible["dti"] == 999]

    if not suspicious.empty:
        matches.append(suspicious)

result = pd.concat(matches, ignore_index=True)

print("\nRECORDS WITH DTI = 999")
print("=" * 60)
print(result.to_string(index=False))

print("\nSUMMARY")
print("=" * 60)
print("Total records:", len(result))
print("\nLoan status:")
print(result["loan_status"].value_counts())
print("\nAnnual income:")
print(result["annual_inc"].describe())

print("\nRaw dataset unchanged.")
