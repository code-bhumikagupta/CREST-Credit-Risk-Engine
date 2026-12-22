import pandas as pd

DATA_PATH = "data/raw/accepted_2007_to_2018Q4.csv.gz"

FEATURES = [
    "inq_last_12m",
    "il_util",
    "mths_since_last_record",
]

results = {}

for chunk in pd.read_csv(
    DATA_PATH,
    compression="gzip",
    usecols=FEATURES + ["loan_status", "issue_d"],
    chunksize=100_000,
    low_memory=False
):
    chunk = chunk[
        chunk["loan_status"].isin(["Fully Paid", "Charged Off"])
    ].copy()

    chunk["issue_year"] = pd.to_datetime(
        chunk["issue_d"],
        format="%b-%Y",
        errors="coerce"
    ).dt.year

    chunk = chunk.dropna(subset=["issue_year"])

    chunk["default"] = (
        chunk["loan_status"] == "Charged Off"
    )

    for feature in FEATURES:
        missing = chunk[feature].isna()

        for group_name, mask in [
            ("Missing", missing),
            ("Populated", ~missing),
        ]:
            grouped = chunk[mask].groupby("issue_year")["default"].agg(
                ["count", "sum"]
            )

            for year, row in grouped.iterrows():
                key = (feature, int(year), group_name)

                if key not in results:
                    results[key] = [0, 0]

                results[key][0] += int(row["count"])
                results[key][1] += int(row["sum"])

print("\nCREST - WITHIN-YEAR MISSINGNESS OUTCOME AUDIT")
print("=" * 85)

for feature in FEATURES:
    print(f"\nFEATURE: {feature}")
    print("-" * 85)
    print(
        f"{'Year':<8}{'Missing N':>14}{'Missing CO%':>15}"
        f"{'Populated N':>16}{'Populated CO%':>17}{'Difference':>15}"
    )

    for year in range(2007, 2019):
        missing = results.get((feature, year, "Missing"), [0, 0])
        populated = results.get((feature, year, "Populated"), [0, 0])

        missing_rate = (
            missing[1] / missing[0] * 100 if missing[0] else float("nan")
        )

        populated_rate = (
            populated[1] / populated[0] * 100
            if populated[0] else float("nan")
        )

        difference = (
            missing_rate - populated_rate
            if missing[0] and populated[0] else float("nan")
        )

        print(
            f"{year:<8}{missing[0]:>14,}{missing_rate:>14.2f}%"
            f"{populated[0]:>16,}{populated_rate:>16.2f}%"
            f"{difference:>14.2f}"
        )

print("\nAudit complete. No dataset changes made.")
