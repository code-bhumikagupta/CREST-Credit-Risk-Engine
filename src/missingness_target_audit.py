import pandas as pd

DATA_PATH = "data/raw/accepted_2007_to_2018Q4.csv.gz"

FEATURES = [
    "mths_since_last_record",
    "mths_since_last_delinq",
    "mths_since_recent_bc_dlq",
    "mths_since_last_major_derog",
    "mths_since_recent_revol_delinq",
    "il_util",
    "mths_since_rcnt_il",
    "inq_last_12m",
    "inq_fi",
    "max_bal_bc",
    "open_acc_6m",
    "open_il_12m",
    "open_il_24m",
    "open_rv_12m",
    "open_rv_24m",
    "total_bal_il",
    "total_cu_tl",
    "open_act_il",
]

results = {
    feature: {
        "missing_total": 0,
        "missing_default": 0,
        "present_total": 0,
        "present_default": 0,
    }
    for feature in FEATURES
}

for chunk in pd.read_csv(
    DATA_PATH,
    compression="gzip",
    usecols=FEATURES + ["loan_status"],
    chunksize=100_000,
    low_memory=False
):
    chunk = chunk[
        chunk["loan_status"].isin(["Fully Paid", "Charged Off"])
    ]

    default = chunk["loan_status"].eq("Charged Off")

    for feature in FEATURES:
        missing = chunk[feature].isna()
        present = ~missing

        r = results[feature]

        r["missing_total"] += int(missing.sum())
        r["missing_default"] += int((missing & default).sum())

        r["present_total"] += int(present.sum())
        r["present_default"] += int((present & default).sum())

print("\nCREST - MISSINGNESS VS HISTORICAL DEFAULT")
print("=" * 85)

for feature, r in results.items():
    missing_rate = (
        r["missing_default"] / r["missing_total"] * 100
        if r["missing_total"] else 0
    )

    present_rate = (
        r["present_default"] / r["present_total"] * 100
        if r["present_total"] else 0
    )

    print(f"\n{feature}")
    print(f"  Missing records: {r['missing_total']:,}")
    print(f"  Charged Off rate when missing: {missing_rate:.2f}%")
    print(f"  Populated records: {r['present_total']:,}")
    print(f"  Charged Off rate when populated: {present_rate:.2f}%")
    print(f"  Difference: {missing_rate - present_rate:+.2f} percentage points")

print("\nAudit complete. No dataset changes made.")
