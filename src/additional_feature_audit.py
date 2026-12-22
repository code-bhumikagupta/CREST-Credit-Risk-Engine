import pandas as pd

DATA_PATH = "data/raw/accepted_2007_to_2018Q4.csv.gz"

FEATURES = [
    "acc_now_delinq", "acc_open_past_24mths", "avg_cur_bal",
    "bc_open_to_buy", "bc_util", "chargeoff_within_12_mths",
    "collections_12_mths_ex_med", "delinq_amnt", "earliest_cr_line",
    "il_util", "inq_fi", "inq_last_12m", "max_bal_bc",
    "mo_sin_old_il_acct", "mo_sin_old_rev_tl_op",
    "mo_sin_rcnt_rev_tl_op", "mo_sin_rcnt_tl", "mort_acc",
    "mths_since_last_delinq", "mths_since_last_major_derog",
    "mths_since_last_record", "mths_since_rcnt_il",
    "mths_since_recent_bc", "mths_since_recent_bc_dlq",
    "mths_since_recent_inq", "mths_since_recent_revol_delinq",
    "num_accts_ever_120_pd", "num_actv_bc_tl", "num_actv_rev_tl",
    "num_bc_sats", "num_bc_tl", "num_il_tl", "num_op_rev_tl",
    "num_rev_accts", "num_rev_tl_bal_gt_0", "num_sats",
    "num_tl_120dpd_2m", "num_tl_30dpd", "num_tl_90g_dpd_24m",
    "num_tl_op_past_12m", "open_acc_6m", "open_act_il",
    "open_il_12m", "open_il_24m", "open_rv_12m", "open_rv_24m",
    "pct_tl_nvr_dlq", "percent_bc_gt_75", "pub_rec_bankruptcies",
    "tax_liens", "tot_coll_amt", "tot_cur_bal", "tot_hi_cred_lim",
    "total_bal_ex_mort", "total_bal_il", "total_bc_limit",
    "total_cu_tl", "total_il_high_credit_limit", "total_rev_hi_lim"
]

TARGET_STATUSES = ["Fully Paid", "Charged Off"]

print("\nCREST - ADDITIONAL FEATURE MISSINGNESS AUDIT")
print("=" * 75)

missing = pd.Series(0, index=FEATURES, dtype="int64")
eligible_records = 0

for chunk in pd.read_csv(
    DATA_PATH,
    compression="gzip",
    usecols=FEATURES + ["loan_status"],
    chunksize=100_000,
    low_memory=False
):
    chunk = chunk[chunk["loan_status"].isin(TARGET_STATUSES)]

    if chunk.empty:
        continue

    eligible_records += len(chunk)
    missing += chunk[FEATURES].isna().sum()

result = pd.DataFrame({
    "missing_count": missing,
    "missing_pct": (missing / eligible_records * 100).round(2),
    "non_missing_count": eligible_records - missing
})

result = result.sort_values("missing_pct", ascending=False)

print(f"\nEligible records: {eligible_records:,}")
print("\nMISSINGNESS BY FEATURE")
print("-" * 75)
print(result.to_string())

print("\nFEATURE COMPLETENESS GROUPS")
print("-" * 75)
print("Complete:", (result["missing_pct"] == 0).sum())
print("Up to 5% missing:", ((result["missing_pct"] > 0) & (result["missing_pct"] <= 5)).sum())
print("5-30% missing:", ((result["missing_pct"] > 5) & (result["missing_pct"] <= 30)).sum())
print("Above 30% missing:", (result["missing_pct"] > 30).sum())

print("\nAudit complete. No dataset changes made.")

