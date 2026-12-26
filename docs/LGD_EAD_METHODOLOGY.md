# CREST — LGD and EAD Estimation Methodology

## 1. Objective

This document describes the historical Loss Given Default (LGD) and Exposure at Default (EAD) proxy methodology implemented in CREST.

The analysis uses the LendingClub accepted-loan dataset (2007–2018 Q4).

The purpose is to estimate historical loss severity for resolved charged-off loans. These estimates are research proxies, not production-grade or regulatory-calibrated LGD/EAD parameters.

## 2. Dataset and cohort

Source:
- LendingClub accepted-loan dataset, 2007–2018 Q4.
- Original raw dataset preserved unchanged.

Cohort:
- Loan status: Charged Off.
- Total charged-off records: 268,559.
- Unique loan IDs: 268,559.
- Duplicate loan IDs: 0.

The analysis is retrospective and restricted to loans recorded as Charged Off. It does not represent all originated loans or all future defaults.

## 3. Fields used

| Field | Purpose |
|---|---|
| funded_amnt | Original funded principal |
| total_rec_prncp | Recorded principal repayments |
| recoveries | Recorded post-charge-off recoveries |
| collection_recovery_fee | Fees associated with recovery collection |
| id | Loan-level identification |

Settlement fields were investigated but are not added to recoveries. Their relationship to recorded recoveries has not been established, so adding settlement amounts could double-count cash flows.

Outstanding principal fields were not used because out_prncp and out_prncp_inv were zero for all resolved loans in the investigated cohort. These values do not establish exposure at the moment of default.

## 4. EAD proxy methodology

The dataset does not provide a verified outstanding principal balance at the exact default date.

Therefore, CREST calculates a historical remaining-principal proxy:

EAD_proxy = funded_amnt - total_rec_prncp

Interpretation:
- funded_amnt is the original funded principal.
- total_rec_prncp is the recorded principal received.
- Their difference is used as a retrospective remaining-principal proxy.

Results:
- Charged-off records: 268,559.
- Positive EAD proxy records: 268,537.
- Zero EAD proxy records: 22.
- Negative EAD proxy records: 0.

The 22 records with zero EAD proxy are excluded from the LGD ratio calculation.

IMPORTANT: This is not verified EAD at default. The dataset does not establish the exact default-date exposure or the timing of all principal cash flows. It must not be presented as a directly observed default-date balance.

## 5. Net recovery methodology

Net recoveries are calculated as:

NetRecoveries = recoveries - collection_recovery_fee

The result is floored at zero to prevent negative recovery amounts.

Settlement amounts are not added because possible overlap with recorded recoveries has not been resolved.

## 6. LGD proxy methodology

For records with positive EAD proxy:

LGD_proxy = 1 - (NetRecoveries / EAD_proxy)

The final LGD proxy is bounded between zero and one:

LGD_proxy = max(0, min(1, LGD_proxy))

This prevents negative loss estimates when recorded recoveries exceed the EAD proxy.

Recovery exceptions:
- 82 positive-EAD records have net recoveries greater than the EAD proxy.
- 4 additional recovery-exceeds-EAD records have zero EAD proxy.
- The 82 positive-EAD records receive an LGD proxy of zero.
- The 22 zero-EAD records are excluded from LGD estimation.

These exceptions are retained in the loan-level output and are not silently deleted.

## 7. Results

| Metric | Result |
|---|---:|
| Charged-off loans | 268,559 |
| Valid EAD proxy records | 268,537 |
| Excluded zero-EAD records | 22 |
| Total EAD proxy | $2,999,584,427.15 |
| Total loss proxy | $2,728,964,862.55 |
| Portfolio-weighted LGD proxy | 90.9781% |
| Mean loan-level LGD proxy | 90.8634% |
| Median loan-level LGD proxy | 91.5424% |

LGD distribution:

| Percentile | LGD proxy |
|---|---:|
| 10th | 81.96% |
| 25th | 88.06% |
| 50th | 91.54% |
| 75th | 100.00% |
| 90th | 100.00% |

Portfolio-weighted LGD is calculated as total loss proxy divided by total EAD proxy. It is not the same as the arithmetic average of individual loan LGDs.

## 8. Validation

The saved loan-level output was validated:

- 268,559 rows.
- 268,559 unique loan IDs.
- Zero duplicate IDs.
- 268,537 valid EAD proxy records.
- Zero missing LGD values among valid records.
- No LGD values below zero or above one.
- 82 recovery-exceeds-EAD exceptions among valid records.
- 4 recovery-exceeds-EAD exceptions among zero-EAD records.
- Recalculated portfolio-weighted LGD: 0.909781, matching the reported result.

## 9. Limitations

1. The EAD proxy is not observed exposure at the exact default date.
2. Principal repayments are cumulative historical amounts; exact cash-flow timing relative to default is not established.
3. Recovery timing and discounting are unavailable in this calculation.
4. Settlement amounts are not incorporated because overlap with recoveries is uncertain.
5. The cohort contains resolved charged-off loans and is subject to historical selection effects.
6. The estimate is not segmented by product, vintage, collateral, or economic scenario.
7. No forward-looking macroeconomic adjustment has been applied.
8. This historical LGD proxy is not calibrated for IFRS 9 or Basel regulatory use.

## 10. Implementation

Script:
- src/estimate_lgd_ead.py

Generated outputs:
- models/lgd_ead/charged_off_lgd_ead_estimates.csv
- models/lgd_ead/lgd_ead_summary.csv

Generated model outputs are excluded from Git. The source script and methodology documentation are version-controlled.

## 11. Future improvements

- Obtain or reconstruct exposure at the actual default date.
- Establish recovery cash-flow dates and apply discounting.
- Investigate settlement and recovery overlap.
- Build segmented LGD estimates by loan grade, vintage, and borrower characteristics.
- Introduce forward-looking macroeconomic adjustments.
- Validate estimates on a separate out-of-time cohort.

## 12. Conclusion

CREST now contains a reproducible historical LGD/EAD proxy estimation pipeline.

The current portfolio-weighted LGD proxy is 90.9781%. It is useful for demonstrating historical loss-severity analysis, but it is not a verified default-date LGD parameter and should not yet be treated as a production ECL input.
