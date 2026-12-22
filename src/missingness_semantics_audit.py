import pandas as pd

DATA_PATH = "data/raw/accepted_2007_to_2018Q4.csv.gz"

COLUMNS = [
    "loan_status",
    "mths_since_last_delinq",
    "delinq_2yrs",
    "num_tl_90g_dpd_24m",
    "mths_since_last_record",
    "pub_rec",
    "tax_liens",
    "mths_since_recent_revol_delinq",
    "mths_since_recent_bc_dlq",
    "num_tl_30dpd",
    "num_accts_ever_120_pd",
]

TARGET_STATUSES = ["Fully Paid", "Charged Off"]

PAIRS = [
    ("mths_since_last_delinq", "delinq_2yrs"),
    ("mths_since_last_delinq", "num_tl_90g_dpd_24m"),
    ("mths_since_last_record", "pub_rec"),
    ("mths_since_last_record", "tax_liens"),
    ("mths_since_recent_revol_delinq", "num_tl_90g_dpd_24m"),
    ("mths_since_recent_bc_dlq", "num_tl_30dpd"),
    ("mths_since_recent_bc_dlq", "num_accts_ever_120_pd"),
]

results = {
    pair: {
        "missing_total": 0,
        "missing_proxy_zero": 0,
        "missing_proxy_nonzero": 0,
        "missing_proxy_unknown": 0,
        "present_total": 0,
        "present_proxy_zero": 0,
        "present_proxy_nonzero": 0,
        "present_proxy_unknown": 0,
    }
    for pair in PAIRS
}

print("\nCREST - MISSINGNESS SEMANTICS INVESTIGATION")
print("=" * 80)

for chunk in pd.read_csv(
    DATA_PATH,
    compression="gzip",
    usecols=COLUMNS,
    chunksize=100_000,
    low_memory=False
):
    chunk = chunk[chunk["loan_status"].isin(TARGET_STATUSES)]

    for feature, proxy in PAIRS:
        missing = chunk[feature].isna()
        proxy_zero = chunk[proxy].eq(0)
        proxy_nonzero = chunk[proxy].gt(0)
        proxy_unknown = chunk[proxy].isna()

        r = results[(feature, proxy)]

        r["missing_total"] += int(missing.sum())
        r["missing_proxy_zero"] += int((missing & proxy_zero).sum())
        r["missing_proxy_nonzero"] += int((missing & proxy_nonzero).sum())
        r["missing_proxy_unknown"] += int((missing & proxy_unknown).sum())

        present = ~missing

        r["present_total"] += int(present.sum())
        r["present_proxy_zero"] += int((present & proxy_zero).sum())
        r["present_proxy_nonzero"] += int((present & proxy_nonzero).sum())
        r["present_proxy_unknown"] += int((present & proxy_unknown).sum())

for (feature, proxy), r in results.items():
    print(f"\nFEATURE: {feature}")
    print(f"COMPARISON: {proxy}")
    print("-" * 65)

    print(
        f"Feature missing: {r['missing_total']:,} records"
    )

    if r["missing_total"]:
        print(
            f"  Proxy = 0: {r['missing_proxy_zero']:,} "
            f"({r['missing_proxy_zero'] / r['missing_total'] * 100:.2f}%)"
        )
        print(
            f"  Proxy > 0: {r['missing_proxy_nonzero']:,} "
            f"({r['missing_proxy_nonzero'] / r['missing_total'] * 100:.2f}%)"
        )
        print(
            f"  Proxy missing: {r['missing_proxy_unknown']:,} "
            f"({r['missing_proxy_unknown'] / r['missing_total'] * 100:.2f}%)"
        )

    print(
        f"Feature present: {r['present_total']:,} records"
    )

    if r["present_total"]:
        print(
            f"  Proxy = 0: {r['present_proxy_zero']:,} "
            f"({r['present_proxy_zero'] / r['present_total'] * 100:.2f}%)"
        )
        print(
            f"  Proxy > 0: {r['present_proxy_nonzero']:,} "
            f"({r['present_proxy_nonzero'] / r['present_total'] * 100:.2f}%)"
        )
        print(
            f"  Proxy missing: {r['present_proxy_unknown']:,} "
            f"({r['present_proxy_unknown'] / r['present_total'] * 100:.2f}%)"
        )

print("\nInvestigation complete. No dataset changes made.")
