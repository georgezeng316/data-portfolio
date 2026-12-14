import pandas as pd

import time
import traceback
from etl import extract, transform, load

from datetime import datetime

import os
from dotenv import load_dotenv

from sqlalchemy import create_engine



# Load variables from .env file
load_dotenv()

# Retrieve the password from the .env file
password = os.getenv("DB_PASSWORD")

# dialect+driver://username:password@host:port/database
engine = create_engine(
    f"postgresql+psycopg2://postgres:{password}@localhost:5432/healthcare_quality"
)


# Run this function before and after each ETL step
# Function for creating an audit entry for reach dataset
def write_audit_record(
    run_id,
    dataset_name,
    dataframe,
    engine
):

    audit_record = pd.DataFrame([
        {
            "run_id": run_id,
            "load_timestamp": datetime.now(),
            "dataset_name": dataset_name,
            "rows_loaded": len(dataframe),
            "missing_values": dataframe.isnull().sum().sum(),
            "error_message": None,
            "status": "SUCCESS"
        }
    ])

    audit_record.to_sql(
        "etl_audit_log",
        engine,
        if_exists="append",
        index=False
    )


# When called at the start of a step, generates a run_id
def generate_run_id() -> str:
    # Human-readable timestamp (for readability)
    return datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Other option: Standard UUID v4 (perhaps for another project)
    # return str(uuid.uuid4())


# Function for running ETL pipeline steps
def run_pipeline():
    run_id = generate_run_id()
    start_time = time.time()
    print(f"=== Starting Healthcare ETL Pipeline | run_id: {run_id} ===")

    steps = [
        #("1. Extract", extract.run),
        ("2. Transform", transform.run),
        ("3. Load", load.run)
    ]

    try:
        for step_name, step_func in steps:
            print(f"\n--- Running {step_name} ---")
            step_func(engine, run_id)
            print(f"--- Completed {step_name} ---")

        elapsed = round(time.time() - start_time, 2)
        print(f"\n=== Pipeline finished successfully in {elapsed}s ===")

    except Exception as e:
        print(f"\n❌ Pipeline failed during {step_name}: {e}")
        traceback.print_exc()
        raise  # Stops immediately so downstream steps don't run on bad data


# Calls the run_pipeline function only if this file is run on its own and not imported
if __name__ == "__main__":
    run_pipeline()