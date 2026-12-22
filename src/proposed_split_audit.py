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
    eligible = chunk["loan_status"].isin(
        ["Fully Paid", "Charged Off"]
    )

    data = chunk.loc[eligible].copy()

    data["issue_year"] = pd.to_datetime(
        data["issue_d"], format="%b-%Y"
    ).dt.year

    data["default"] = (
        data["loan_status"] == "Charged Off"
    ).astype(int)

    data["period"] = pd.cut(
        data["issue_year"],
        bins=[2006, 2011, 2012, 2013],
        labels=["Train", "Validation", "Test"],
    )

    summary = data.groupby(
        ["period", "term"],
        observed=True
    ).agg(
        loans=("default", "size"),
        charged_off=("default", "sum"),
    )

    frames.append(summary)

result = pd.concat(frames).groupby(
    level=[0, 1]
).sum()

result["charged_off_rate_pct"] = (
    result["charged_off"] / result["loans"] * 100
)

print("\nCREST - PROPOSED CHRONOLOGICAL SPLIT")
print("=" * 90)
print(result.round(2).to_string())

print("\nOverall period statistics:")
overall = result.groupby(level=0)[
    ["loans", "charged_off"]
].sum()

overall["charged_off_rate_pct"] = (
    overall["charged_off"] / overall["loans"] * 100
)

print(overall.round(2).to_string())

print("\nAudit complete. No dataset changes made.")
