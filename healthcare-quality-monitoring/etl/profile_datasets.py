import pandas as pd

from utils.paths import RAW_DIR


# This script checks for column names of each dataset
DATASETS = [
    "hospitals",
    "hcahps",
    "unplanned_visits",
    "timely_care",
    "spending"
]

for dataset in DATASETS:

    print(RAW_DIR)
    print((RAW_DIR / f"{dataset}.csv").exists())

    df = pd.read_csv(
        RAW_DIR / f"{dataset}.csv",
        low_memory=False
    )

    print("\n" + "=" * 50)
    print(dataset.upper())
    print("=" * 50)

    print("Rows:", len(df))
    print("Columns:", len(df.columns))

    print("\nColumns:")
    print(df.columns.tolist())