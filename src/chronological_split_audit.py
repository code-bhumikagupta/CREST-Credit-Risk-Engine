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
    eligible = chunk["loan_status"].isin(["Fully Paid", "Charged Off"])
    data = chunk.loc[eligible].copy()

    data["issue_year"] = pd.to_datetime(
        data["issue_d"], format="%b-%Y"
    ).dt.year

    data["default"] = (data["loan_status"] == "Charged Off").astype(int)

    frames.append(
        data.groupby(["issue_year", "term"]).agg(
            loans=("default", "size"),
            charged_off=("default", "sum"),
            charged_off_rate=("default", "mean"),
        )
    )

result = pd.concat(frames).groupby(level=[0, 1]).sum()

result["charged_off_rate"] = (
    result["charged_off"] / result["loans"] * 100
)

print("\nCREST - CHRONOLOGICAL SPLIT INVESTIGATION")
print("=" * 90)
print(result.round(2).to_string())

print("\nInvestigation complete. No dataset changes made.")
