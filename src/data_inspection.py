
from pathlib import Path
import pandas as pd

# Locate the compressed LendingClub dataset
DATA_PATH = Path("data/raw/accepted_2007_to_2018Q4.csv.gz")

print("CREST - LendingClub Dataset Inspection")
print("-" * 45)

# Check whether the dataset exists
if not DATA_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_PATH.resolve()}")

print(f"Dataset found: {DATA_PATH.resolve()}")

# Read only the column names
columns = pd.read_csv(DATA_PATH, compression="gzip", nrows=0).columns

print(f"\nTotal number of columns: {len(columns)}")

print("\nColumn names:")
for column in columns:
    print(column)

# Read only five sample records
sample = pd.read_csv(DATA_PATH, compression="gzip", nrows=5)

print("\nFirst five records:")
print(sample.head().to_string())

print("\nDataset inspection completed.")
