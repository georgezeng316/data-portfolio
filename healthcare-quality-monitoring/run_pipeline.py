import pandas as pd

import time
import traceback
from etl import extract, transform, load

from datetime import datetime

import os
from dotenv import load_dotenv

from sqlalchemy import create_engine

from etl import data_quality_checks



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
    run_id: str,
    etl_stage: str,
    dataset_name: str,
    engine,
    rows_loaded: int | None = None,
    status: str = "SUCCESS",
    error_message: str | None = None
):

    audit_record = pd.DataFrame([
        {
            "run_id": run_id,
            "timestamp": datetime.now(),
            "etl_stage": etl_stage,
            "dataset_name": dataset_name,
            "rows_loaded": rows_loaded,
            "error_message": error_message,
            "status": status
        }
    ])

    try:
        audit_record.to_sql(
            "etl_audit_log",
            engine,
            if_exists="append",
            index=False,
        )
    except Exception as db_err:
        print(f"⚠️ Warning: Could not write to etl_audit_log: {db_err}")


# When called at the start of a step, generates a run_id
def generate_run_id() -> str:
    # Human-readable timestamp (for readability)
    return datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Other option: Standard UUID v4 (perhaps for another project)
    # return str(uuid.uuid4())


# Function for running ETL pipeline steps
def run_pipeline():
    run_id = generate_run_id()
    # run_id = "test_API_failure"
    # run_id = "test_missing_expected_column"
    start_time = time.time()

    print(f"=== Starting Healthcare ETL Pipeline | run_id: {run_id} ===")

    # --- STEP 1: EXTRACT (calls run_post_extract_checks internally) ---
    print("\n--- Running 1. Extract ---")
    total_extracted_rows = 0

    for name, dataset_id in extract.DATASETS.items():
        try:
            rows = extract.run_dataset(engine, run_id, name, dataset_id)
            total_extracted_rows += rows

            write_audit_record(
                run_id=run_id,
                etl_stage="extract",
                dataset_name=name,
                engine=engine,
                rows_loaded=rows,
                status="SUCCESS"
            )
        except Exception as e:
            print(f"\n❌ Pipeline failed during 1. Extract on '{name}': {e}")
            
            # Convert the exception object to a plain string before inserting
            err_msg = f"{type(e).__name__}: {str(e)}"

            write_audit_record(
                run_id=run_id,
                etl_stage="extract",
                dataset_name=name,
                engine=engine,
                status="FAILED",
                error_message=err_msg
            )
            
            traceback.print_exc()
            raise

    print(f"--- Completed 1. Extract ({total_extracted_rows} total rows) ---")

    # --- STEP 2: TRANSFORM ---
    print("\n--- Running 2. Transform ---")
    total_transformed_rows = 0

    for name in transform.TRANSFORMERS:
        try:
            rows = transform.run_dataset(engine, run_id, name)
            total_transformed_rows += rows
            
            write_audit_record(
                run_id=run_id,
                etl_stage="transform",
                dataset_name=name,
                engine=engine,
                rows_loaded=rows,
                status="SUCCESS"
            )
        except Exception as e:
            print(f"\n❌ Pipeline failed during 2. Transform: {e}")

            # Convert the exception object to a plain string before inserting
            err_msg = f"{type(e).__name__}: {str(e)}"
            
            write_audit_record(
                run_id,
                etl_stage="transform",
                dataset_name=name,
                engine=engine,
                status="FAILED",
                error_message=err_msg
            )
            
            traceback.print_exc()
            raise

    print(f"--- Completed 2. Transform ({total_transformed_rows} total rows) ---")

    # --- STEP 3: LOAD + POST-LOAD DQ CHECKS ---
    print("\n--- Running 3. Load ---")
    total_loaded_rows = 0

    for table_name in load.LOAD_ORDER:
        try:
            row_count = load.run_dataset(engine, run_id, table_name)
            total_loaded_rows += row_count

            write_audit_record(
                run_id=run_id,
                etl_stage="load",
                dataset_name=table_name,
                engine=engine,
                rows_loaded=row_count,
                status="SUCCESS",
            )
        except Exception as e:
            print(f"\n❌ Pipeline failed during 3. Load: {e}")

            # Convert the exception object to a plain string before inserting
            err_msg = f"{type(e).__name__}: {str(e)}"
            
            write_audit_record(
                run_id=run_id,
                etl_stage="load",
                dataset_name=table_name,
                engine=engine,
                status="FAILED",
                error_message=err_msg
            )
            
            traceback.print_exc()
            raise

    try:
        print("Running post-load data quality checks...")
        data_quality_checks.run_post_load_checks(run_id, engine, pipeline_stage="post_load")
    except Exception as e:
        print(f"\n❌ Pipeline failed during post-load data quality checks: {e}")

        err_msg = f"{type(e).__name__}: {str(e)}"

        write_audit_record(
            run_id=run_id,
            etl_stage="post_load_dq",
            dataset_name="all_tables",
            engine=engine,
            status="FAILED",
            error_message=err_msg,
        )

        traceback.print_exc()
        raise

    print(f"--- Completed 3. Load ({total_loaded_rows} total rows) ---")

    elapsed = round(time.time() - start_time, 2)
    print(f"\n=== Pipeline finished successfully in {elapsed}s ===")


# Calls the run_pipeline function only if this file is run on its own and not imported
if __name__ == "__main__":
    run_pipeline()


# Possbile Enhancements:
# - (minor) remove loop in data_quality_checks.run_post_load_checks and rely on loop in run_pipeline
# - Automation with DAG and orchestrator
# - PySpark and Snowflake integration 


# Improvements Made to Initial Code:
# - run_id (UUID or timestamp) for etl_audit_log and data_quality_metrics for easy joins
# - single entry point (step runner) to run everything: run_pipeline.py
# - proper handling of 'Not Available' and 'Not Applicable' values in the tranform step
# - context preservation by including a companion flag/status column for cells transformed to NULL that were 'Not Available' or 'Not Applicable'
# - keeping numerical datatypes as is for aggregations and BI visualizations instead of forcing VARCHAR due to N/A cell values
# - throw and handle exceptions for fails at each ETL stage
# - DQ (data quality) status for different relevant metrics: # of rows/columns, missing values, missing rows, completeness
# - log data quality checks after each ETL step
# - in etl_audit_log have each row represent each dataset within the extract and transform stages
# - move dataset level loops out of each ETL step script and into step runner aligning with dataset-level logging to etl_audit_log