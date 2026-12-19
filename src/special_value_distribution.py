from pathlib import Path
import pandas as pd

DATA_PATH = Path("data/raw/accepted_2007_to_2018Q4.csv.gz")

columns = [
    "loan_status", "annual_inc", "dti",
    "fico_range_low", "fico_range_high"
]

results = {
    "dti_999": {},
    "dti_negative": {},
    "dti_over_100": {},
    "zero_income": {},
    "income_over_1m": {},
    "fico_difference": {}
}

for chunk in pd.read_csv(
    DATA_PATH,
    compression="gzip",
    usecols=columns,
    chunksize=100_000
):
    data = chunk[
        chunk["loan_status"].isin(["Fully Paid", "Charged Off"])
    ].copy()

    for key, condition in {
        "dti_999": data["dti"] == 999,
        "dti_negative": data["dti"] < 0,
        "dti_over_100": data["dti"] > 100,
        "zero_income": data["annual_inc"] == 0,
        "income_over_1m": data["annual_inc"] > 1_000_000,
        "fico_difference": (
            data["fico_range_high"] - data["fico_range_low"]
        ) != 4
    }.items():
        subset = data.loc[condition, "loan_status"].value_counts()

        for status, count in subset.items():
            results[key][status] = (
                results[key].get(status, 0) + int(count)
            )

print("\nSPECIAL VALUE DISTRIBUTION BY LOAN STATUS")
print("=" * 55)

for key, counts in results.items():
    print(f"\n{key}:")
    for status in ["Fully Paid", "Charged Off"]:
        print(f"  {status:<15}: {counts.get(status, 0):,}")

print("\nInvestigation completed. Raw data unchanged.")
