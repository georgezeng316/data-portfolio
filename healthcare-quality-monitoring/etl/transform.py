import pandas as pd

from utils.paths import RAW_DIR
from utils.paths import PROCESSED_DIR


quality_summary = []

# Data Quality Report Function
def data_quality_report(df, dataset_name):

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

    quality_summary.append({
        "dataset": dataset_name,
        "rows": len(df),
        "columns": len(df.columns),
        "duplicates": df.duplicated().sum(),
        "missing_cells": df.isnull().sum().sum()
    })

# Process Hospitals Dimension Table
hospitals = pd.read_csv(
    RAW_DIR / "hospitals.csv",
    low_memory=False
)

hospitals = hospitals.rename(
    columns={
        "facility_name": "hospital_name",
        "citytown": "city",
        "countyparish": "county",
        "hospital_overall_rating": "overall_rating",
        "meets_criteria_for_birthing_friendly_designation": "birthing_friendly"
    }
)

dim_hospitals = hospitals[
    [
        "facility_id",
        "hospital_name",
        "address",
        "city",
        "state",
        "zip_code",
        "county",
        "hospital_type",
        "hospital_ownership",
        "emergency_services",
        "overall_rating",
        "birthing_friendly"
    ]
].copy()


# Create Quality Report 
data_quality_report(
    dim_hospitals,
    "dim_hospitals"
)

# Save Processed Dimension Table
dim_hospitals.to_csv(
    PROCESSED_DIR /
    "dim_hospitals.csv",
    index=False
)

# Process Fact Tables
# Patient Survey
hcahps = pd.read_csv(
    RAW_DIR / "hcahps.csv",
    low_memory=False
)

# Change format of dates ahead of uploading to SQL or else load.py will throw error
hcahps["start_date"] = pd.to_datetime(hcahps["start_date"], errors="coerce").dt.date
hcahps["end_date"] = pd.to_datetime(hcahps["end_date"], errors="coerce").dt.date

fact_hcahps = hcahps[
    [
        "facility_id",
        "hcahps_measure_id",
        "hcahps_question",
        "hcahps_answer_description",
        "patient_survey_star_rating",
        "hcahps_answer_percent",
        "start_date",
        "end_date"
    ]
].copy()

data_quality_report(
    fact_hcahps,
    "fact_hcahps"
)

fact_hcahps.to_csv(
    PROCESSED_DIR /
    "fact_hcahps.csv",
    index=False
)

# Unplanned Visits
unplanned_visits = pd.read_csv(
    RAW_DIR / "unplanned_visits.csv",
    low_memory=False
)

# Change format of dates ahead of uploading to SQL or else load.py will throw error
unplanned_visits["start_date"] = pd.to_datetime(unplanned_visits["start_date"], errors="coerce").dt.date
unplanned_visits["end_date"] = pd.to_datetime(unplanned_visits["end_date"], errors="coerce").dt.date

fact_unplanned_visits = unplanned_visits[
    [
        "facility_id",
        "measure_id",
        "measure_name",
        "score",
        "compared_to_national",
        "denominator",
        "start_date",
        "end_date"
    ]
].copy()

data_quality_report(
    fact_unplanned_visits,
    "fact_unplanned_visits"
)

fact_unplanned_visits.to_csv(
    PROCESSED_DIR /
    "fact_unplanned_visits.csv",
    index=False
)

# Timely Care
timely_care = pd.read_csv(
    RAW_DIR / "timely_care.csv",
    low_memory=False
)

timely_care = timely_care.rename(
    columns={
        "_condition": "condition"
    }
)
# Change format of dates ahead of uploading to SQL or else load.py will throw error
timely_care["start_date"] = pd.to_datetime(timely_care["start_date"], errors="coerce").dt.date
timely_care["end_date"] = pd.to_datetime(timely_care["end_date"], errors="coerce").dt.date

fact_timely_care = timely_care[
    [
        "facility_id",
        "measure_id",
        "measure_name",
        "score",
        "condition",
        "sample",
        "start_date",
        "end_date"
    ]
].copy()

data_quality_report(
    fact_timely_care,
    "fact_timely_care"
)

fact_timely_care.to_csv(
    PROCESSED_DIR /
    "fact_timely_care.csv",
    index=False
)

# Spending
spending = pd.read_csv(
    RAW_DIR / "spending.csv",
    low_memory=False
)

# Change format of dates ahead of uploading to SQL or else load.py will throw error
spending["start_date"] = pd.to_datetime(spending["start_date"], errors="coerce").dt.date
spending["end_date"] = pd.to_datetime(spending["end_date"], errors="coerce").dt.date

fact_spending = spending[
    [
        "facility_id",
        "measure_id",
        "measure_name",
        "score",
        "start_date",
        "end_date"
    ]
].copy()

data_quality_report(
    fact_spending,
    "fact_spending"
)

fact_spending.to_csv(
    PROCESSED_DIR /
    "fact_spending.csv",
    index=False
)

# Export Quality Report
quality_df = pd.DataFrame(
    quality_summary
)

quality_df.to_csv(
    PROCESSED_DIR / "data_quality_summary.csv",
    index=False
)

# Validate facility_id to be used as the primary key for dimension table
print(f"\nNumber of uniques in facility_id: {dim_hospitals["facility_id"].nunique()}")

print(f"Number of rows in dim_hospitals: {len(dim_hospitals)}")
# If numbers match, then good