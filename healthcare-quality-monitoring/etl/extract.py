import pandas as pd

import time
from datetime import datetime

import requests

from utils.paths import RAW_DIR

# For starting at different positions in main loop. Used for testing
from itertools import islice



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
def build_url(dataset_id, offset):

    return (
        "https://data.cms.gov/provider-data/"
        f"api/1/datastore/query/{dataset_id}/0"
        f"?offset={offset}"
    )


# Download Function
def download_dataset(name, dataset_id):

    all_records = []

    offset = 0

    print(f"Downloading {name}...")

    while True:

        url = build_url(dataset_id, offset)

        # A timeout prevents the script from hanging forever if connection to CMS stalls
        response = requests.get(url, timeout=30)

        # Catch server hiccups
        response.raise_for_status()

        # # Status 200 means good
        # print(f"\nStatus Code: {response.status_code}")

        # Save data from the response
        data = response.json()

        # Extracts a list of key-value pairs (dictionary) from data
        records = data["results"]

        all_records.extend(records)

        print(
            f"{name}: "
            f"{len(all_records)} / "
            f"{data["count"]}"
        )

        if len(all_records) >= data["count"]:
            break

        limit = data["query"]["limit"]
        
        offset += limit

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

    print("API Count:",
        data["count"]
    )

    expected_count = data["count"]

    if len(all_records) != expected_count:
        print("WARNING: Extraction count mismatch")
    else:
        print("Extraction validated")

    file_path = RAW_DIR / f"{name}.csv"

    df.to_csv(
        file_path,
        index=False
    )

    print(
        f"Saved to: {file_path}"
    )
        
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


# Main Loop
def run(run_id: str | None = None):
    # Fallback if extract.py is run standalone outside of run_pipeline.py
    run_id = run_id or datetime.now().strftime("%Y%m%d_%H%M%S")

    total_rows = 0

    for name, dataset_id in DATASETS.items():

        rows = download_dataset(
            name,
            dataset_id
        )
        
        total_rows += rows

        # break   # Stop loop after first dataset for checks
        

    print("\nExtraction Complete")

    print(
        f"Total Rows: {total_rows}"
    )

    print(
        f"Timestamp: {datetime.now()}"
    )

if __name__ == "__main__":
    run()