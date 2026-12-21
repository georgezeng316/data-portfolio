import pandas as pd

import time
from datetime import datetime

import requests

from utils.paths import RAW_DIR

# For starting at different positions in main loop. Used for testing
from itertools import islice

from etl import data_quality_checks

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine



# Create Dataset Configuration
DATASETS = {
    "hospitals": "xubh-q36u",
    "hcahps": "dgck-syfz",
    "unplanned_visits": "632h-zaca",
    "timely_care": "yv7e-xc69",
    "spending": "rrqw-56er",
    "footnote_crosswalk": "y9us-9xdf"
}


# Build URL Generator
def build_url(dataset_id: str, offset: int) -> str:

    return (
        "https://data.cms.gov/provider-data/"
        f"api/1/datastore/query/{dataset_id}/0"
        f"?offset={offset}"
    )


# Function for fetching data with exponential backoff
# Handles interruptions in connection and retries
def fetch_with_backoff(url, max_retries=4, base_delay=2):
    for attempt in range(max_retries):
        # # Controlled API failure TEST
        # # COMMENT after testing
        # response = requests.get(url, timeout=0.0001)

        # A timeout prevents the script from hanging forever if connection to CMS stalls
        response = requests.get(url, timeout=30)
        
        if response.status_code == 200:
            return response
        
        if response.status_code in (502, 503, 504):
            # Respect Retry-After header if CMS provides one, otherwise back off
            retry_after = response.headers.get("Retry-After")
            wait = int(retry_after) if retry_after and retry_after.isdigit() else base_delay * (2 ** attempt)
            print(f"Server returned {response.status_code}. Retrying in {wait}s...")
            time.sleep(wait)
        else:
            response.raise_for_status()
            
    raise RuntimeError(f"CMS API still unavailable after {max_retries} attempts.")


# Download Function
def download_dataset(run_id: str, engine: Engine, name: str, dataset_id: str) -> int:

    all_records = []

    offset = 0

    print(f"Downloading {name}...")

    while True:

        url = build_url(dataset_id, offset)

        response = fetch_with_backoff(url, max_retries=5, base_delay=2)
      
        # Catch server hiccups
        response.raise_for_status()

        # # Status 200 means good
        # print(f"\nStatus Code: {response.status_code}")

        # Save data from the response
        data = response.json()

        # Extracts a list of key-value pairs (dictionary) from data
        records = data["results"]

        if not records and len(all_records) < data["count"]:
            raise ValueError(
                f"{name}: Empty API page at offset {offset}"
            )

        all_records.extend(records)

        print(
            f"{name}: "
            f"{len(all_records)} / "
            f"{data["count"]}"
        )

        if len(all_records) >= data["count"]:
            break

        offset += len(records)

        # # Add a tiny pause in the pagination loop to stay under CMS's rate limit
        # # Avoids triggering 403 Forbidden error
        # time.sleep(0.5)

    df = pd.DataFrame(all_records)


    # # Checking for pagination for each dataset before automating extraction
    # url = build_url(dataset_id, offset=0)

    # print(f"Downloading {name}...")

    # response = requests.get(url)

    # data = response.json()

    # print(data["query"])

    # df = pd.DataFrame(data["results"])

    # print(
    #     "Records Returned:",
    #     len(df)
    # )

    # print(
    #     "Total Records Available:",
    #     data["count"]
    # )

    expected_count = data["count"]

    print("API Count:", expected_count)

    if len(all_records) != expected_count:
        raise ValueError(
            f"{name}: Extraction count mismatch. "
            f"Expected {expected_count}, "
            f"received {len(all_records)}."
        )

    print("Extraction validated")

    file_path = RAW_DIR / f"{name}.csv"

    df.to_csv(
        file_path,
        index=False
    )

    print(f"Saved to: {file_path}")

    # Post extract data quality check
    data_quality_checks.run_post_extract_checks(run_id, engine, df, name, pipeline_stage="post_extract")
    
    return len(df)

    # # Check what the data type is. Usually either a dictionary or list
    # print(type(data))

    # # If it's a dictionary, great. Check the keys
    # if isinstance(data, dict):
    #     print(data.keys())

    # print("\nFirst 3 records:")

    # # Check the first 3 records to see the structure
    # print(data["results"][:3])

    # return


# Single-dataset entry point called by run_pipeline.py
def run_dataset(engine: Engine, run_id: str, name: str, dataset_id: str) -> int:
    return download_dataset(run_id, engine, name, dataset_id)


# Standalone runner if extract.py is executed directly
def run(engine: Engine, run_id: str | None = None):

    # Fallback if extract.py is run standalone outside of run_pipeline.py
    run_id = run_id or datetime.now().strftime("%Y%m%d_%H%M%S")

    total_rows = 0

    for name, dataset_id in DATASETS.items():

        rows = run_dataset(engine, run_id, name, dataset_id)

        total_rows += rows
        # break   # Stop loop after first dataset for checks
        
    print("\nExtraction Complete")
    print(f"Total Rows: {total_rows}")
    print(f"Timestamp: {datetime.now()}")

if __name__ == "__main__":
    load_dotenv()
    password = os.getenv("DB_PASSWORD")
    standalone_engine = create_engine(
        f"postgresql+psycopg2://postgres:{password}@localhost:5432/healthcare_quality"
    )
    run(standalone_engine)