import pandas as pd
import numpy as np

from utils.paths import RAW_DIR
from utils.paths import PROCESSED_DIR

from datetime import datetime

from etl import data_quality_checks

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine



# Function for validating that all required columns are present in raw dataset
def validate_required_columns(df, required_columns, dataset_name):

    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(
            f"{dataset_name}: Missing required columns: "
            f"{sorted(missing)}"
        )


# Helper function called from transform_timely_care
# Split score column in fact_timely_care before loading into SQL
def transform_timely_care_score(fact_timely_care: pd.DataFrame, score_col: str = 'score') -> pd.DataFrame:
    fact_timely_care = fact_timely_care.copy()
    
    # 1. Clean whitespace and convert missing placeholders to NaN
    cleaned = (
        fact_timely_care[score_col]
        .astype(str)
        .str.strip()
        .replace({
            'Not Available': np.nan,
            'Not Applicable': np.nan,
            'nan': np.nan,
            'None': np.nan,
            '': np.nan
        })
    )
    
    # 2. Extract numeric scores (text values like 'low' become NaN)
    fact_timely_care['score_numeric'] = pd.to_numeric(cleaned, errors='coerce')
    
    # 3. Extract categorical tiers (rows with a valid value that isn't numeric)
    fact_timely_care['score_category'] = np.where(
        cleaned.notna() & fact_timely_care['score_numeric'].isna(),
        cleaned.str.title(),  # Converts 'very high' -> 'Very High'
        np.nan
    )
    
    # 4. Map ordinal rank so SQL/BI tools sort tiers properly instead of alphabetically
    tier_order = {'Low': 1, 'Medium': 2, 'High': 3, 'Very High': 4}
    fact_timely_care['score_category_rank'] = fact_timely_care['score_category'].map(tier_order).astype('Int64')
    
    # 5. Drop the raw mixed-type column (optional: comment out if you want to keep it)
    fact_timely_care = fact_timely_care.drop(columns=[score_col])
    
    return fact_timely_care


### Note: For all tables, footnote columns are kept from the raw datasets
### for values that are 'Not Available'/'Not Applicable'


# Function for Processing Hospitals Dimension Table
# To be called from run_pipeline.py
def transform_hospitals(engine: Engine, run_id: str) -> int:
    
    hospitals = pd.read_csv(
        RAW_DIR / "hospitals.csv",
        low_memory=False
    )

    validate_required_columns(
        hospitals,
        [
            "facility_id",
            "facility_name",
            "address",
            "citytown",
            "state",
            "zip_code",
            "countyparish",
            "hospital_type",
            "hospital_ownership",
            "emergency_services",
            "meets_criteria_for_birthing_friendly_designation",
            "hospital_overall_rating",
            "hospital_overall_rating_footnote"
        ],
        "hospitals"
    )

    hospitals = hospitals.rename(
        columns={
            "facility_name": "hospital_name",
            "citytown": "city",
            "countyparish": "county",
            "hospital_overall_rating": "overall_rating",
            "hospital_overall_rating_footnote": "overall_rating_footnote",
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
            "birthing_friendly",
            "overall_rating",
            "overall_rating_footnote"
        ]
    ].copy()

    # Handle 'Not Available' in overall_rating column
    dim_hospitals['overall_rating'] = dim_hospitals['overall_rating'].replace('Not Available', np.nan)

    # Validate facility_id to be used as the primary key for dimension table
    print(f"\nNumber of uniques in facility_id: {dim_hospitals["facility_id"].nunique()}")
    print(f"Number of rows in dim_hospitals: {len(dim_hospitals)}")
    # If numbers match, then good

    # Create Quality Report 
    data_quality_checks.run_post_transform_checks(
        run_id,
        engine,
        dim_hospitals,
        "dim_hospitals",
        pipeline_stage="post_transform"
    )

    # Save Processed Dimension Table
    dim_hospitals.to_csv(
        PROCESSED_DIR /
        "dim_hospitals.csv",
        index=False
    )

    return len(dim_hospitals)


# Functions for Processing Fact Tables
# To be called from run_pipeline.py

# Patient Survey
def transform_hcahps(engine: Engine, run_id: str) -> int:
    hcahps = pd.read_csv(
        RAW_DIR / "hcahps.csv",
        low_memory=False
    )

    # # Controlled schema validation failure TEST
    # # COMMENT after testing
    # hcahps = hcahps.drop(columns=["patient_survey_star_rating"])

    validate_required_columns(
        hcahps,
        [
            "facility_id",
            "hcahps_measure_id",
            "hcahps_question",
            "hcahps_answer_description",
            "patient_survey_star_rating",
            "patient_survey_star_rating_footnote",
            "hcahps_answer_percent",
            "hcahps_answer_percent_footnote",
            "start_date",
            "end_date"
        ],
        "hcahps"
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
            "patient_survey_star_rating_footnote",
            "hcahps_answer_percent",
            "hcahps_answer_percent_footnote",
            "start_date",
            "end_date"
        ]
    ].copy()

    # Handle 'Not Available'/'Not Applicable' in patient_survey_star_rating and hcahps_answer_percent columns
    fact_hcahps[['patient_survey_star_rating', 'hcahps_answer_percent']] = fact_hcahps[['patient_survey_star_rating', 'hcahps_answer_percent']].replace(['Not Available', 'Not Applicable'], np.nan)

    for col in ["patient_survey_star_rating", "hcahps_answer_percent"]:
        fact_hcahps[col] = pd.to_numeric(fact_hcahps[col], errors="coerce")

    data_quality_checks.run_post_transform_checks(
        run_id,
        engine,
        fact_hcahps,
        "fact_hcahps",
        pipeline_stage="post_transform"
    )

    fact_hcahps.to_csv(
        PROCESSED_DIR /
        "fact_hcahps.csv",
        index=False
    )

    return len(fact_hcahps)


# Unplanned Visits
def transform_unplanned_visits(engine: Engine, run_id: str) -> int:
    unplanned_visits = pd.read_csv(
        RAW_DIR / "unplanned_visits.csv",
        low_memory=False
    )

    validate_required_columns(
        unplanned_visits,
        [
            "facility_id",
            "measure_id",
            "measure_name",
            "compared_to_national",
            "denominator",
            "score",
            "footnote",
            "start_date",
            "end_date"
        ],
        "unplanned_visits"
    )

    # Change format of dates ahead of uploading to SQL or else load.py will throw error
    unplanned_visits["start_date"] = pd.to_datetime(unplanned_visits["start_date"], errors="coerce").dt.date
    unplanned_visits["end_date"] = pd.to_datetime(unplanned_visits["end_date"], errors="coerce").dt.date

    fact_unplanned_visits = unplanned_visits[
        [
            "facility_id",
            "measure_id",
            "measure_name",
            "compared_to_national",
            "denominator",
            "score",
            "footnote",
            "start_date",
            "end_date"
        ]
    ].copy()

    # Handle 'Not Available' in score and denominator columns
    fact_unplanned_visits[['score', 'denominator']] = fact_unplanned_visits[['score', 'denominator']].replace('Not Available', np.nan)

    for col in ["score", "denominator"]:
        fact_unplanned_visits[col] = pd.to_numeric(
            fact_unplanned_visits[col], errors="coerce"
        )
    
    data_quality_checks.run_post_transform_checks(
        run_id,
        engine,
        fact_unplanned_visits,
        "fact_unplanned_visits",
        pipeline_stage="post_transform"
    )

    fact_unplanned_visits.to_csv(
        PROCESSED_DIR /
        "fact_unplanned_visits.csv",
        index=False
    )

    return len(fact_unplanned_visits)


# Timely Care
def transform_timely_care(engine: Engine, run_id: str) -> int:
    timely_care = pd.read_csv(
        RAW_DIR / "timely_care.csv",
        low_memory=False
    )

    validate_required_columns(
        timely_care,
        [
            "facility_id",
            "measure_id",
            "measure_name",
            "score",
            "_condition",
            "sample",
            "footnote",
            "start_date",
            "end_date"
        ],
        "timely_care"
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
            "footnote",
            "start_date",
            "end_date"
        ]
    ].copy()

    # Handle 'Not Available'/'Not Applicable' in score and sample columns
    fact_timely_care[['score', 'sample']] = fact_timely_care[['score', 'sample']].replace(['Not Available', 'Not Applicable'], np.nan)

    fact_timely_care = transform_timely_care_score(fact_timely_care)

    for col in ["score_numeric", "sample"]:
        fact_timely_care[col] = pd.to_numeric(fact_timely_care[col], errors="coerce")

    data_quality_checks.run_post_transform_checks(
        run_id,
        engine,
        fact_timely_care,
        "fact_timely_care",
        pipeline_stage="post_transform"
    )

    fact_timely_care.to_csv(
        PROCESSED_DIR /
        "fact_timely_care.csv",
        index=False
    )

    return len(fact_timely_care)


# Spending
def transform_spending(engine: Engine, run_id: str) -> int:
    spending = pd.read_csv(
        RAW_DIR / "spending.csv",
        low_memory=False
    )

    validate_required_columns(
        spending,
        [
            "facility_id",
            "measure_id",
            "measure_name",
            "score",
            "start_date",
            "end_date"
        ],
        "spending"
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

    # Handle 'Not Available'/'Not Applicable' in patient_survey_star_rating and hcahps_answer_percent columns
    fact_spending['score'] = fact_spending['score'].replace(['Not Available'], np.nan)

    fact_spending["score"] = pd.to_numeric(fact_spending["score"], errors="coerce")

    data_quality_checks.run_post_transform_checks(
        run_id,
        engine,
        fact_spending,
        "fact_spending",
        pipeline_stage="post_transform"
    )

    fact_spending.to_csv(
        PROCESSED_DIR /
        "fact_spending.csv",
        index=False
    )

    return len(fact_spending)


# Footnote Crosswalk
def transform_footnote_crosswalk(engine: Engine, run_id: str) -> int:
    footnote_crosswalk = pd.read_csv(
        RAW_DIR / "footnote_crosswalk.csv",
        low_memory=False
    )

    validate_required_columns(
        footnote_crosswalk,
        [
            "footnote",
            "footnote_text"
        ],
        "footnote_crosswalk"
    )

    data_quality_checks.run_post_transform_checks(
        run_id,
        engine,
        footnote_crosswalk,
        "footnote_crosswalk",
        pipeline_stage="post_transform"
    )

    footnote_crosswalk.to_csv(
            PROCESSED_DIR /
            "footnote_crosswalk.csv",
            index=False
        )

    return len(footnote_crosswalk)


# Registry mapping dataset names to their transform functions
TRANSFORMERS = {
    "hospitals": transform_hospitals,
    "hcahps": transform_hcahps,
    "unplanned_visits": transform_unplanned_visits,
    "timely_care": transform_timely_care,
    "spending": transform_spending,
    "footnote_crosswalk": transform_footnote_crosswalk,
}


# Single-dataset entry point called by run_pipeline.py
def run_dataset(engine: Engine, run_id: str, name: str) -> int:
    if name not in TRANSFORMERS:
        raise ValueError(f"Unknown dataset for transform: {name}")
    print(f"Transforming {name}...")
    return TRANSFORMERS[name](engine, run_id)


# Standalone runner if transform.py is executed directly
def run(engine: Engine, run_id: str | None = None):
    run_id = run_id or datetime.now().strftime("%Y%m%d_%H%M%S")

    for name in TRANSFORMERS:
        run_dataset(engine, run_id, name)


if __name__ == "main":
    load_dotenv()
    password = os.getenv("DB_PASSWORD")
    standalone_engine = create_engine(
        f"postgresql+psycopg2://postgres:{password}@localhost:5432/healthcare_quality"
    )
    run(standalone_engine)