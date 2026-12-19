
from pathlib import Path
import pandas as pd

DATA_PATH = Path("data/raw/accepted_2007_to_2018Q4.csv.gz")

print("CREST - Loan Status Analysis")
print("-" * 40)

# Store counts for each loan status
status_counts = {}
total_rows = 0

# Read the dataset in chunks to control memory usage
for chunk in pd.read_csv(
    DATA_PATH,
    compression="gzip",
    usecols=["loan_status"],
    chunksize=100_000
):
    total_rows += len(chunk)

    # Count missing statuses separately
    counts = chunk["loan_status"].fillna("<MISSING>").value_counts()

    for status, count in counts.items():
        status_counts[status] = status_counts.get(status, 0) + int(count)

# Display results
print(f"\nTotal loan records: {total_rows:,}")

print("\nLoan status distribution:")
print("-" * 40)

for status, count in sorted(
    status_counts.items(),
    key=lambda item: item[1],
    reverse=True
):
    percentage = (count / total_rows) * 100
    print(f"{status:<30} {count:>12,} ({percentage:>6.2f}%)")

print("\nStatus analysis completed.")
