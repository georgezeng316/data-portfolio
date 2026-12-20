import pandas as pd

from datetime import datetime

from sqlalchemy import inspect
from sqlalchemy.engine import Engine



MISSING_PLACEHOLDERS = ["Not Applicable", "Not Available"]


def _evaluate_and_log(
    run_id: str,
    df: pd.DataFrame,
    dataset_name: str,
    engine: Engine,
    pipeline_stage: str,
) -> dict[str, float | int]:
    
    """Calculates standard DQ metrics for a DataFrame and writes them in a single batch."""
    rows = len(df)
    columns = len(df.columns)
    total_cells = rows * columns

    missing_values = int(
        df.isnull().sum().sum() + df.isin(MISSING_PLACEHOLDERS).sum().sum()
    )
    duplicate_rows = int(df.duplicated().sum())
    completeness_pct = (
        round((1 - (missing_values / total_cells)) * 100, 2)
        if total_cells > 0
        else 0.0
    )

    metrics = {
        "rows": rows,
        "columns": columns,
        "missing_values": missing_values,
        "duplicate_rows": duplicate_rows,
        "completeness_pct": completeness_pct
    }

    check_time = datetime.now()
    records = pd.DataFrame([
        {
            "run_id": run_id,
            "check_timestamp": check_time,
            "dataset_name": dataset_name,
            "pipeline_stage": pipeline_stage,
            "metric_name": metric_name,
            "metric_value": metric_value
        }
        for metric_name, metric_value in metrics.items()
    ])

    records.to_sql(
        "data_quality_metrics",
        engine,
        if_exists="append",
        index=False,
    )

    return metrics


def run_post_extract_checks(
    run_id: str,
    engine: Engine,
    df: pd.DataFrame,
    dataset_name: str,
    pipeline_stage: str = "post_extract",
):
    _evaluate_and_log(run_id, df, dataset_name, engine, pipeline_stage)


def run_post_transform_checks(
    run_id: str,
    engine: Engine,
    df: pd.DataFrame,
    dataset_name: str,
    pipeline_stage: str = "post_transform",
):
    metrics = _evaluate_and_log(run_id, df, dataset_name, engine, pipeline_stage)

    print("\n" + "=" * 50)
    print(dataset_name.upper())
    print("=" * 50)
    print(f"Rows: {metrics['rows']}")
    print(f"Columns: {metrics['columns']}")
    print(f"Duplicates: {metrics['duplicate_rows']}")

    missing = df.isnull().sum().sort_values(ascending=False)
    print("\nTop Missing Fields:")
    print(missing.head(10))
    print()


def run_post_load_checks(
    run_id: str,
    engine: Engine,
    pipeline_stage: str = "post_load",
):
    excluded_tables = {"etl_audit_log", "data_quality_metrics"}

    tables_to_check = [
        table
        for table in inspect(engine).get_table_names(schema="public")
        if table not in excluded_tables
    ]

    for table_name in tables_to_check:
        df = pd.read_sql_table(table_name, con=engine)
        _evaluate_and_log(run_id, df, table_name, engine, pipeline_stage)