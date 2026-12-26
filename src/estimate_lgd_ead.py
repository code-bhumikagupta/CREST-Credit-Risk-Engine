from pathlib import Path

import numpy as np
import pandas as pd


RAW_DATA_PATH = Path("data/raw/accepted_2007_to_2018Q4.csv.gz")
OUTPUT_DIR = Path("models/lgd_ead")
LOAN_OUTPUT_PATH = OUTPUT_DIR / "charged_off_lgd_ead_estimates.csv"
SUMMARY_OUTPUT_PATH = OUTPUT_DIR / "lgd_ead_summary.csv"

CHUNK_SIZE = 100_000


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    required_columns = [
        "id",
        "loan_status",
        "funded_amnt",
        "total_rec_prncp",
        "recoveries",
        "collection_recovery_fee",
    ]

    estimates = []

    print("Reading charged-off loans in chunks...")

    for chunk in pd.read_csv(
        RAW_DATA_PATH,
        compression="gzip",
        usecols=required_columns,
        chunksize=CHUNK_SIZE,
        low_memory=False,
    ):
        charged_off = chunk[
            chunk["loan_status"] == "Charged Off"
        ].copy()

        if charged_off.empty:
            continue

        numeric_columns = [
            "funded_amnt",
            "total_rec_prncp",
            "recoveries",
            "collection_recovery_fee",
        ]

        for column in numeric_columns:
            charged_off[column] = pd.to_numeric(
                charged_off[column],
                errors="coerce",
            )

        charged_off["ead_proxy"] = (
            charged_off["funded_amnt"]
            - charged_off["total_rec_prncp"]
        )

        charged_off["net_recoveries"] = (
            charged_off["recoveries"]
            - charged_off["collection_recovery_fee"]
        ).clip(lower=0)

        charged_off["valid_ead"] = (
            charged_off["ead_proxy"] > 0
        )

        charged_off["recovery_exceeds_ead"] = (
            charged_off["net_recoveries"]
            > charged_off["ead_proxy"]
        )

        valid = charged_off["valid_ead"]

        charged_off["recovery_used"] = np.nan
        charged_off["loss_proxy"] = np.nan
        charged_off["lgd_proxy"] = np.nan

        charged_off.loc[valid, "recovery_used"] = np.minimum(
            charged_off.loc[valid, "net_recoveries"],
            charged_off.loc[valid, "ead_proxy"],
        )

        charged_off.loc[valid, "loss_proxy"] = (
            charged_off.loc[valid, "ead_proxy"]
            - charged_off.loc[valid, "recovery_used"]
        )

        charged_off.loc[valid, "lgd_proxy"] = (
            charged_off.loc[valid, "loss_proxy"]
            / charged_off.loc[valid, "ead_proxy"]
        )

        estimates.append(
            charged_off[
                [
                    "id",
                    "funded_amnt",
                    "total_rec_prncp",
                    "ead_proxy",
                    "recoveries",
                    "collection_recovery_fee",
                    "net_recoveries",
                    "recovery_used",
                    "loss_proxy",
                    "lgd_proxy",
                    "valid_ead",
                    "recovery_exceeds_ead",
                ]
            ]
        )

    result = pd.concat(estimates, ignore_index=True)

    valid = result[result["valid_ead"]].copy()

    total_loans = len(result)
    valid_loans = len(valid)
    excluded_loans = total_loans - valid_loans

    total_ead = valid["ead_proxy"].sum()
    total_loss = valid["loss_proxy"].sum()

    weighted_lgd = (
        total_loss / total_ead
        if total_ead > 0
        else np.nan
    )

    print("\nLGD / EAD ESTIMATION RESULTS")
    print("=" * 65)

    print(f"Charged-off loans: {total_loans:,}")
    print(f"Valid EAD proxy records: {valid_loans:,}")
    print(f"Excluded zero/nonpositive EAD records: {excluded_loans:,}")
    print(
        "Recovery exceeds EAD records:",
        int(result["recovery_exceeds_ead"].sum()),
    )

    print("\nEAD PROXY")
    print("-" * 65)
    print(valid["ead_proxy"].describe().round(2).to_string())

    print("\nNET RECOVERIES")
    print("-" * 65)
    print(valid["net_recoveries"].describe().round(2).to_string())

    print("\nLGD PROXY DISTRIBUTION")
    print("-" * 65)
    print(
        valid["lgd_proxy"]
        .describe(percentiles=[0.10, 0.25, 0.50, 0.75, 0.90])
        .round(4)
        .to_string()
    )

    print("\nPORTFOLIO-LEVEL RESULTS")
    print("-" * 65)
    print(f"Total EAD proxy:       ${total_ead:,.2f}")
    print(f"Total loss proxy:      ${total_loss:,.2f}")
    print(f"Portfolio-weighted LGD: {weighted_lgd:.4%}")
    print(f"Average loan-level LGD: {valid['lgd_proxy'].mean():.4%}")
    print(f"Median loan-level LGD:  {valid['lgd_proxy'].median():.4%}")

    result.to_csv(LOAN_OUTPUT_PATH, index=False)

    summary = pd.DataFrame(
        [
            {
                "charged_off_loans": total_loans,
                "valid_ead_records": valid_loans,
                "excluded_ead_records": excluded_loans,
                "recovery_exceeds_ead_records": int(
                    result["recovery_exceeds_ead"].sum()
                ),
                "total_ead_proxy": total_ead,
                "total_loss_proxy": total_loss,
                "portfolio_weighted_lgd": weighted_lgd,
                "mean_lgd": valid["lgd_proxy"].mean(),
                "median_lgd": valid["lgd_proxy"].median(),
            }
        ]
    )

    summary.to_csv(SUMMARY_OUTPUT_PATH, index=False)

    print("\nOUTPUT FILES")
    print("-" * 65)
    print(LOAN_OUTPUT_PATH)
    print(SUMMARY_OUTPUT_PATH)


if __name__ == "__main__":
    main()
