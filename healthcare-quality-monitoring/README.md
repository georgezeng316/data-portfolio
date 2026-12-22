# Healthcare Quality Monitoring System

**End-to-End Data Engineering Pipeline | Python • PostgreSQL • SQL • Power BI**

## Project Overview

The **Healthcare Quality Monitoring System** is an end-to-end data engineering pipeline that extracts U.S. hospital quality data from the [Centers for Medicare & Medicaid Services (CMS) Provider Data Catalog](https://data.cms.gov/provider-data/datasets), cleans, standardizes, and validates the records, and loads them into a PostgreSQL star schema for Power BI reporting.

Beyond standard ETL, the pipeline implements **run-level observability** (`run_id` tracking), **stage-level data quality monitoring**, **contextual missing-value preservation**, and **automated `pytest` failure testing**.

## Technology Stack

| Technology | Purpose |
| :--- | :--- |
| **Python & Pandas** | ETL orchestration, schema standardization, and validation |
| **Requests** | CMS REST API integration with dynamic pagination |
| **PostgreSQL & SQLAlchemy** | Relational data warehouse (star schema) and loading |
| **pytest** | Automated unit and failure-scenario testing |
| **Power BI** | Clinical analytics and ETL pipeline health monitoring |

## Data Sources & Volume

Data is extracted from five primary CMS datasets plus the footnote reference table:

| Dataset | Dataset ID | Initial Rows | Purpose |
| :--- | :---: | ---: | :--- |
| Hospital General Information | `xubh-q36u` | 5,435 | Hospital characteristics and overall ratings |
| Patient Survey (HCAHPS) | `dgck-syfz` | 512,209 | Patient experience measurements |
| Unplanned Hospital Visits | `632h-zaca` | 67,018 | Readmissions and unplanned care utilization |
| Timely and Effective Care | `yv7e-xc69` | 161,313 | Clinical process and care delivery measurements |
| Medicare Spending Per Beneficiary | `rrqw-56er` | 4,623 | Hospital spending efficiency |
| Footnote Crosswalk | `y9us-9xdf` | — | Interpretation of reported data limitations |

## System Architecture

```mermaid
flowchart TD
    A["CMS Provider Data APIs"]
    B["Python Extraction"]
    C["Raw CSV Storage"]
    D["Python Transformation"]
    E["Processed CSV Storage"]
    F[("PostgreSQL Data Warehouse")]
    G["Power BI Dashboards"]

    H["Data Quality Checks"]
    I[("Data Quality Metrics")]
    J[("ETL Audit Log")]
    K["run_pipeline.py"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G

    B --> H
    D --> H
    F --> H

    H --> I
    K --> B
    K --> D
    K --> F
    K --> J

    I --> G
    J --> G
```

## Data Warehouse Design

The PostgreSQL warehouse follows a **star schema** centered on `dim_hospitals` (`facility_id` PK) with many-to-one relationships across four clinical fact tables, supported by metadata and operational observability tables:

![Star Schema](reports/star_schema.png)

* **Dimension & Reference Tables:**
  * `dim_hospitals`: Core facility attributes (`facility_id` PK, name, location, hospital type, ownership, emergency/birthing services, and overall star rating).
  * `footnote_crosswalk`: Lookup definitions explaining CMS reporting limitations and suppressed values.
* **Fact Tables** *(joined to `dim_hospitals` via `facility_id`)*:
  * `fact_hcahps`: Patient survey star ratings and response percentages across HCAHPS measures.
  * `fact_unplanned_visits`: Hospital readmission and unplanned-visit rates, denominators, and national comparisons.
  * `fact_timely_care`: Clinical process scores standardized into numeric values and categorical ranks.
  * `fact_spending`: Medicare Spending Per Beneficiary (MSPB) efficiency ratios.
* **Pipeline Observability Tables** *(omitted from ERD above for clarity)*:
  * `etl_audit_log`: Logs `run_id`, timestamp, stage, dataset, rows loaded, status, and error messages.
  * `data_quality_metrics`: Tracks `run_id`, stage, dataset, and quality metrics (`row_count`, `column_count`, `missing_values`, `missing_rows`, `completeness`, and `duplicate_records`).


## Key Engineering Highlights

*   **Dynamic API Pagination & Reconciliation:** Reads pagination metadata directly from CMS API responses rather than hardcoding page sizes, then reconciles extracted row counts against source API totals.
*   **Contextual Missing-Value Handling:** Converts nonnumeric placeholders such as `"Not Available"` and `"Not Applicable"` into SQL-compatible `NULL` values while retaining available CMS footnote information to support interpretation.
*   **Mixed-Type Score Separation:** Splits clinical score columns containing both numbers and text labels into `score_numeric`, `score_category`, and `score_category_rank` for clean sorting and aggregation.
*   **Schema Preservation & Observability:** Enforces database-defined primary keys and explicit column schemas in PostgreSQL rather than letting Pandas overwrite tables, and validates API timeout and schema-error handling via `pytest`.

## Power BI Dashboard

The Power BI report (`powerbi/healthcare_quality_monitoring.pbix`) contains three interactive pages:

1.  **Hospital Overview:** Total hospitals, average ratings, rating coverage, and geographic/ownership breakdowns.
    ![Hospital Overview](reports/hospital_overview.png)
2.  **Clinical Performance:** Patient experience, readmissions, timely care, and spending metrics filtered to prevent incompatible aggregations.
    ![Clinical Performance](reports/clinical_performance.png)
3.  **Pipeline Monitoring:** Execution history, pass/fail status, missing-value distribution, and dataset completeness across ETL stages.
    ![Pipeline Monitoring](reports/pipeline_monitoring.png)

## Project Structure

```text
healthcare-quality-monitoring/
├── data/
│   ├── raw/
│   └── processed/
├── etl/
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   ├── data_quality_checks.py
│   └── profile_datasets.py
├── sql/
│   ├── 01_create_dimensions.sql
│   ├── 02_create_facts.sql
│   └── 03_create_audit_tables.sql
├── tests/
│   ├── test_extraction.py
│   ├── test_transformation.py
│   ├── test_loading.py
│   └── test_pipeline.py
├── powerbi/
│   └── healthcare_quality_monitoring.pbix
├── reports/
│   ├──star_schema.png
│   ├── hospital_overview.png
│   ├── clinical_performance.png
│   └── pipeline_monitoring.png
├── utils/
│   └── paths.py
├── run_pipeline.py
├── requirements.txt
└── README.md
```

## Setup & Usage

### 1. Clone and Install Dependencies
```bash
git clone https://github.com/georgezeng316/data-portfolio.git
cd data-portfolio/healthcare-quality-monitoring
python -m pip install -r requirements.txt
```

### 2. Configure PostgreSQL and Environment Variables
1. Create a PostgreSQL database named `healthcare_quality` and run the scripts in `sql/` in numerical order (`01` through `03`).
2. Create a `.env` file in `healthcare-quality-monitoring/` with your database credentials:
   ```env
   DB_PASSWORD=<your_postgresql_password>
   ```

### 3. Run the Pipeline and Tests
```bash
# Execute full ETL pipeline
python run_pipeline.py

# Run automated pytest suite
python -m pytest tests/ -v
```

## Results

*   Successfully extracted and processed five CMS hospital datasets.
*   Implemented a PostgreSQL star schema supporting clinical analytics.
*   Validated pipeline execution through repeated successful runs.
*   Tested API and schema-related failure scenarios.
*   Developed three interactive Power BI reporting pages.

## Future Enhancements

*   Orchestrate scheduled runs with **Apache Airflow** and containerize with **Docker**.
*   Implement incremental loading, configurable data quality thresholds, and automated failure alerts.
*   Add GitHub Actions CI/CD to run `pytest` automatically on pull requests.

## Data Attribution

Data is sourced from the [CMS Provider Data Catalog](https://data.cms.gov/provider-data/datasets). This is an independent portfolio project and is not affiliated with or endorsed by CMS.