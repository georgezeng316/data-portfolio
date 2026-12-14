import pandas as pd

from utils.paths import PROCESSED_DIR
from pathlib import Path

import os
from dotenv import load_dotenv

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from datetime import datetime



# Load variables from .env file
load_dotenv()

# Retrieve the password from the .env file
password = os.getenv("DB_PASSWORD")

# dialect+driver://username:password@host:port/database
engine = create_engine(
    f"postgresql+psycopg2://postgres:{password}@localhost:5432/healthcare_quality"
)


# # Test Connection
# with engine.connect() as conn:
#     print("Successfully connected to PostgreSQL!")


# Columns that should stay strings so leading zeros and IDs aren't mangled
STR_COLS = ["facility_id", "zip_code", "state", "measure_id", "patient_survey_star_rating_footnote"]


# Read tables from CSV files after transform
# Explicitly force string datatype for fields that are only numerical but must be preserved as is
# i.e. in case of leading zeros
def _read_table_csv(csv_path: Path) -> pd.DataFrame:
    # Read header first so we only apply dtype=str to columns present in that CSV
    header_cols = pd.read_csv(csv_path, nrows=0).columns
    dtype_map = {col: str for col in STR_COLS if col in header_cols}
    return pd.read_csv(csv_path, dtype=dtype_map)


# Function that will run this load.py using run_id
def run(
    engine: Engine,
    run_id: str | None = None,
) -> dict[str, int]:
    """
    Reads transformed CSVs for all 5 tables from `processed_dir`, loads them into
    PostgreSQL in dependency order, and logs results to `etl_audit_log`.
    """
    run_id = run_id or datetime.now().strftime("%Y%m%d_%H%M%S")
    audit_records = []
    loaded_counts = {}

    # Enforce load order: dimension table first, then fact tables
    load_order = [
        "dim_hospitals",
        "fact_hcahps",
        "fact_unplanned_visits",
        "fact_timely_care",
        "fact_spending",
    ]

    try:
        for table_name in load_order:
            csv_path = PROCESSED_DIR / f"{table_name}.csv"
            try:
                df = _read_table_csv(csv_path)
                with engine.begin() as conn:
                    conn.exec_driver_sql(f"TRUNCATE TABLE {table_name} RESTART IDENTITY CASCADE;")
                    df.to_sql(
                        table_name,
                        conn,   # Pass `conn` (not `engine`) so truncate + insert are atomic
                        if_exists="append",
                        index=False,
                        method="multi",
                        chunksize=10000,
                    )
                row_count = len(df)
                loaded_counts[table_name] = row_count
                audit_records.append({
                    "run_id": run_id,
                    "load_timestamp": datetime.now(),   # Rename to timestamp
                    "dataset_name": table_name,
                    "rows_loaded": row_count,
                    "missing_values": df.isnull().sum().sum(),
                    "error_message": None,
                    "status": "SUCCESS"
                })
                # Print Status Update
                print("Table Loaded Successfully")
                print(
                    f"{table_name}"
                    f"rows: {len(df)}"
                    f"columns: {len(df.columns)}"
                )
            except Exception as e:
                audit_records.append({
                    "run_id": run_id,
                    "load_timestamp": datetime.now(),
                    "dataset_name": table_name,
                    "rows_loaded": 0,
                    "missing_values": 0,
                    "error_message": str(e)[:500],
                    "status": "FAILED"
                })
                raise

        return loaded_counts

    finally:
        if audit_records:
            pd.DataFrame(audit_records).to_sql(
            "etl_audit_log", engine, if_exists="append", index=False
        )


if __name__ == "__main__":
    run(engine)