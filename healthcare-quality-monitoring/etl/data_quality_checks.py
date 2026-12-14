import pandas as pd

from datetime import datetime

from sqlalchemy import inspect



# Function that loads metrics to the SQL data_quality_metrics table
def write_data_quality_record(
    run_id,
    date,
    dataset_name,
    metric_name,
    metric_value,
    engine        
):

    data_quality_record = pd.DataFrame([
        {
            "run_id": run_id,
            "check_timestamp": date,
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


# Function for running post transform checks
# Checks for missingness, duplicate rows, and completeness and writes metrics to SQL
def run_post_transform_checks(
    run_id,
    df,
    dataset_name,
    engine
):

    print("\n" + "=" * 50)
    print(dataset_name.upper())
    print("=" * 50)

    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")

    duplicates = df.duplicated().sum()

    print(f"Duplicates: {duplicates}")

    missing = (
        df.isnull()
        .sum()
        .sort_values(ascending=False)
    )

    print("\nTop Missing Fields:")

    print(
        missing.head(10)
    )

    write_data_quality_record(
        run_id,
        datetime.now(),
        dataset_name,
        "rows",
        len(df),
        engine
    )

    write_data_quality_record(
        run_id,
        datetime.now(),
        dataset_name,
        "columns",
        len(df.columns),
        engine
    )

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
        run_id,
        datetime.now(),
        dataset_name,
        "missing_values",
        missing_values,
        engine
    )

    duplicate_rows = (
        df.duplicated()
        .sum()
    )

    write_data_quality_record(
        run_id,
        datetime.now(),
        dataset_name,
        "duplicate_rows",
        duplicate_rows,
        engine
    )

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
        run_id,
        datetime.now(),
        dataset_name,
        "completeness_pct",
        completeness_pct,
        engine
    )


# Function for running post load checks
# Checks for missingness, duplicate rows, and completeness and writes metrics to SQL
# For loop that goes through each dataset in SQL and calls the function
def run_post_load_checks(run_id, engine):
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

        # Number of Rows
        rows = len(df)

        write_data_quality_record(
            run_id,
            datetime.now(),
            dataset,
            "rows",
            rows,
            engine
        )

        # Number of Columns
        columns = len(df.columns)

        write_data_quality_record(
            run_id,
            datetime.now(),
            dataset,
            "columns",
            columns,
            engine
        )
        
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
            run_id,
            datetime.now(),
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
            run_id,
            datetime.now(),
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
            run_id,
            datetime.now(),
            dataset,
            "completeness_pct",
            completeness_pct,
            engine
        )


# Keeping things basic for this project
# Improvements to be made include:
# - proper run_id (UUID or timestamp) for etl_audit_log and data_quality_metrics for easy joins
# - throw and handle exceptions for fails at each ETL stage
# - log data quality checks after transform and eventually after extract
# - single entry point to run everything
# - DQ (data quality) status for different metrics

# Improvements Made:
# - proper handling of 'Not Available' and 'Not Applicable' values in the tranform step
# - context preservation by including a companion flag/status column for cells transformed to NULL that were 'Not Available' or 'Not Applicable'
# - keeping numerical datatypes as is for aggregations and BI visualizations instead of forcing VARCHAR due N/A cell values