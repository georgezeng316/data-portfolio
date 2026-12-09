import pandas as pd

from utils.paths import RAW_DIR
from utils.paths import PROCESSED_DIR

import os
from dotenv import load_dotenv

from sqlalchemy import create_engine
from sqlalchemy import inspect

# Load variables from .env file
load_dotenv()

# Retrieve the password from the .env file
password = os.getenv("DB_PASSWORD")

# dialect+driver://username:password@host:port/database
engine = create_engine(
    f"postgresql+psycopg2://postgres:{password}@localhost:5432/healthcare_quality"
)

# Function that loads metrics to the SQL data_quality_metrics table
def write_data_quality_record(
    dataset_name,
    metric_name,
    metric_value,
    engine        
):

    data_quality_record = pd.DataFrame([
        {
            "dataset_name": dataset_name,
            "metric_name": metric_name,
            "metric_value": metric_value
        }
    ])

    data_quality_record.to_sql(
            "data_quality_metrics",
            engine,
            if_exists="append",
            index=False
        )

# Main loop
# For loop that goes through each dataset in SQL and calls the function
# Each loop will call the function with missingness, duplicate rows, and completeness metrics
excluded_datasets = {
    "etl_audit_log",
    "data_quality_metrics"
}

datasets_to_check = {
    dataset
    for dataset in inspect(engine).get_table_names(schema="public")
        if dataset not in excluded_datasets
}

for dataset in datasets_to_check:
    df = pd.read_sql_table(dataset, con=engine)
    
    # Missing Values
    missing_values = (
        df.isnull()
        .sum()
        .sum()
        +
        df.isin(['Not Applicable', 'Not Available'])
        .sum()
        .sum()
    )

    write_data_quality_record(
        dataset,
        "missing_values",
        missing_values,
        engine
    )

    # Duplicate Rows
    duplicate_rows = (
        df.duplicated()
        .sum()
    )

    write_data_quality_record(
        dataset,
        "duplicate_rows",
        duplicate_rows,
        engine
    )

    # Completeness
    completeness_pct = (
        1 -
        (
            (
                df.isnull()
                .sum()
                .sum()
                +
                df.isin(['Not Applicable', 'Not Available'])
                .sum()
                .sum()
            )
            /
            (
                len(df)
                * len(df.columns)
            )
        )
    ) * 100

    write_data_quality_record(
        dataset,
        "completeness_pct",
        completeness_pct,
        engine
    )

# Keeping things basic for this project
# Improvements to be made include:
# - keeping numerical datatypes as is for aggregations and BI visualizations instead of forcing VARCHAR due N/A cell values
# - proper run_id (UUID or timestamp) for etl_audit_log and data_quality_metrics for easy joins
# - log data quality checks after transform and load, and eventually after extract

# Improvements Made:
# - proper handling of 'Not Available' and 'Not Applicable' values in the tranform step
# - context preservation by including a companion flag/status column for cells transformed to NULL that were 'Not Available' or 'Not Applicable'
