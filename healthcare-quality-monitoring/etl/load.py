import pandas as pd

from utils.paths import RAW_DIR
from utils.paths import PROCESSED_DIR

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

# # Test Connection
# with engine.connect() as conn:
#     print("Successfully connected to PostgreSQL!")

# Function for creating an audit entry for reach dataset
def write_audit_record(
    dataset_name,
    dataframe,
    engine,
    status="SUCCESS",
    errors_detected=0
):

    audit_record = pd.DataFrame([
        {
            "dataset_name": dataset_name,
            "rows_loaded": len(dataframe),
            "missing_values": dataframe.isnull().sum().sum(),
            "errors_detected": errors_detected,
            "status": status
        }
    ])

    audit_record.to_sql(
        "etl_audit_log",
        engine,
        if_exists="append",
        index=False
    )

# Load Processed File
dim_hospitals = pd.read_csv(
    PROCESSED_DIR / "dim_hospitals.csv"
)

fact_hcahps = pd.read_csv(
    PROCESSED_DIR / "fact_hcahps.csv"
)

fact_unplanned_visits = pd.read_csv(
    PROCESSED_DIR / "fact_unplanned_visits.csv"
)

fact_timely_care = pd.read_csv(
    PROCESSED_DIR / "fact_timely_care.csv"
)

fact_spending = pd.read_csv(
    PROCESSED_DIR / "fact_spending.csv"
)

# Explicitly force string datatype for fields that are only numerical but must be preserved as is
# i.e. in case of leading zeros
dim_hospitals[["facility_id","zip_code"]] = (
    dim_hospitals[["facility_id","zip_code"]]
    .astype(str)
)

fact_hcahps["facility_id"] = (
    fact_hcahps["facility_id"]
    .astype(str)
)

fact_unplanned_visits["facility_id"] = (
    fact_unplanned_visits["facility_id"]
    .astype(str)
)

fact_timely_care["facility_id"] = (
    fact_timely_care["facility_id"]
    .astype(str)
)

fact_spending["facility_id"] = (
    fact_spending["facility_id"]
    .astype(str)
)

# Truncate existing tables to keep the columns and their data types and the PRIMARY KEY constraint for facility_id
# Load to PostgreSQL and write each table's audit record
with engine.begin() as conn:

    conn.exec_driver_sql(
        "TRUNCATE TABLE dim_hospitals;"
    )

dim_hospitals.to_sql(
    "dim_hospitals",
    engine,
    if_exists="append",
    index=False,
    chunksize=10000,
    method="multi"
)

write_audit_record(
    "dim_hospitals",
    dim_hospitals,
    engine
)

with engine.begin() as conn:

    conn.exec_driver_sql(
        "TRUNCATE TABLE fact_hcahps;"
    )

fact_hcahps.to_sql(
    "fact_hcahps",
    engine,
    if_exists="append",
    index=False,
    chunksize=10000,
    method="multi"
)

write_audit_record(
    "fact_hcahps",
    fact_hcahps,
    engine
)

with engine.begin() as conn:

    conn.exec_driver_sql(
        "TRUNCATE TABLE fact_unplanned_visits;"
    )

fact_unplanned_visits.to_sql(
    "fact_unplanned_visits",
    engine,
    if_exists="append",
    index=False,
    chunksize=10000,
    method="multi"
)

write_audit_record(
    "fact_unplanned_visits",
    fact_unplanned_visits,
    engine
)

with engine.begin() as conn:

    conn.exec_driver_sql(
        "TRUNCATE TABLE fact_timely_care;"
    )


fact_timely_care.to_sql(
    "fact_timely_care",
    engine,
    if_exists="append",
    index=False,
    chunksize=10000,
    method="multi"
)

write_audit_record(
    "fact_timely_care",
    fact_timely_care,
    engine
)

with engine.begin() as conn:

    conn.exec_driver_sql(
        "TRUNCATE TABLE fact_spending;"
    )


fact_spending.to_sql(
    "fact_spending",
    engine,
    if_exists="append",
    index=False,
    chunksize=10000,
    method="multi"
)

write_audit_record(
    "fact_spending",
    fact_spending,
    engine
)

# Print Status Updates
print("Tables Loaded Successfully")

print(
    f"dim_hospitals: {len(dim_hospitals)}"
)

print(
    f"fact_hcahps: {len(fact_hcahps)}"
)

print(
    f"fact_unplanned_visits: {len(fact_unplanned_visits)}"
)

print(
    f"fact_timely_care: {len(fact_timely_care)}"
)

print(
    f"fact_spending: {len(fact_spending)}"
)