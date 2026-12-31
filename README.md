# Data Analytics Portfolio

Welcome to my data analytics portfolio!

This repository showcases my end-to-end analytics projects demonstrating how I clean, model, and analyze complex datasets to uncover business insights, define KPIs, and build decision-ready dashboards.

My workflow bridges exploratory analysis, SQL data modeling, statistical testing, and Power BI reporting; translating raw operational and marketplace data into clear recommendations.

## Portfolio at a Glance

| Project | Focus Area | Tech Stack |
| :--- | :--- | :--- |
| **[Healthcare Quality Monitoring System](./healthcare-quality-monitoring)** | ETL Pipeline & Data Monitoring | `Python`, `SQL`, `PostgreSQL`, `Power BI` |
| **[NYC Airbnb Market Analysis](./airbnb-analysis)** | Exploratory Data Analysis & Business Intelligence | `Python` - (`Pandas`, `NumPy`, `Matplotlib`, `Seaborn`), `SQL`, `PostgreSQL`, `Power BI` |
| **[Credit Card Fraud Detection](./risk-anomaly-detection)** | Predictive Modeling & Anomaly Detection | `Python` - (`Scikit-Learn`, `RandomForest`, `XGBoost`, `Matplotlib`, `Seaborn`) |

---

## Technical Skills

| Category | Technologies & Skills |
|---|---|
| Programming | Python, SQL |
| Data Analysis | Pandas, NumPy, Exploratory Data Analysis |
| Data Visualization | Power BI, Matplotlib, Seaborn |
| Databases | PostgreSQL, Relational Database Design |
| Data Engineering | ETL Pipelines, REST APIs, Data Warehousing, Data Quality Monitoring |
| Data Science | Statistical Analysis, Predictive Modeling, Machine Learning |
| Development Tools | Git, GitHub, VS Code, pytest |

---

## Featured Projects

### 1. [Healthcare Quality Monitoring System](./healthcare-quality-monitoring)
**Data Pipeline & BI | Python • SQL • PostgreSQL • Power BI**

Developed an end-to-end data engineering pipeline that extracts hospital quality data from the Centers for Medicare & Medicaid Services (CMS), transforms and validates the records, and loads them into a PostgreSQL star schema for analytical reporting.

**Key Highlights:**
- Enables the monitoring of quality-of-care metrics across 5400+ CMS registered hospitals in the US.
- The average HCAHPS (Hospital Consumer Assessment of Healthcare Providers and Systems) rating for all rated hospitals is 3.2 out of 5.
- In all states except for 6, the average time patients spent in the Emergency Department is 150-200 minutes.

<p align="center">
  <img src="healthcare-quality-monitoring/reports/hospital_overview.png" alt="Overview of Hospitals" width="48%">
  <img src="healthcare-quality-monitoring/reports/pipeline_monitoring.png" alt="Pipeline Monitoring" width="48%">
</p>

**Tech Stack:** Python, Pandas, SQL, PostgreSQL, pytest, Power BI

**Skills Demonstrated:** ETL Development, API Integration, Dimensional Modeling, Data Validation, PostgreSQL, Power BI

---

### 2. [NYC Airbnb Market Analysis](./airbnb-analysis)
**Marketplace Analytics | Python • SQL • PostgreSQL • Power BI**

An exploratory data analysis project examining Airbnb listing data to identify patterns and generate actionable insights.

**Key Highlights:**
- Analyzed Airbnb listing data from the NYC marketplace to identify pricing trends, market concentration, and revenue opportunities.
- Location and room type were stronger pricing drivers than review volume, availability, or minimum-night requirements.
- Entire-home listings generated approximately 136% higher rates than private-room listings.
- A meaningful portion of marketplace inventory appears to be controlled by professional operators.

<p align="center">
  <img src="airbnb-analysis/figures/borough_prices.png" alt="Average Price by Borough" width="48%">
  <img src="airbnb-analysis/figures/room_type_prices.png" alt="Average Price by Room Type" width="48%">
</p>

**Tech Stack:** Python, Pandas, Matplotlib, Seaborn, SQL, PostgreSQL, Power BI

**Skills Demonstrated:** Data Cleaning, Exploratory Data Analysis, SQL, Data Visualization, Business Intelligence

---

### 3. [Credit Card Fraud Detection](./risk-anomaly-detection)
**Risk & Anomaly Detection | Python • Machine Learning • Statistical Analysis**

Built and tuned classification models (Python, XGBoost) on the IEEE-CIS Kaggle dataset using feature engineering, statistical analysis, and decision-threshold optimization to balance fraud recall against false positives.

**Key Highlights:**
- Fraudulent transactions accounted for approximately 3.5% of all observations, creating a highly imbalanced classification problem.
- Accuracy proved to be an unreliable performance metric. The baseline model achieved 97% accuracy while detecting no fraudulent transactions.
- Threshold tuning significantly altered model behavior and demonstrated the trade-off between fraud detection coverage and false-positive investigations.
- Feature engineering produced larger improvements than algorithm changes alone.

<p align="center">
  <img src="risk-anomaly-detection/reports/feature_importance.png" alt="Feature Importance" width="48%">
  <img src="risk-anomaly-detection/reports/threshold_tradeoff.png" alt="Threshold Tradeoff" width="48%">
</p>

**Tech Stack:** Python, Scikit-learn, Pandas, XGBoost

**Skills Demonstrated:** Python, Statistical Analysis, Feature Engineering, Predictive Modeling, Model Evaluation

---

## Repository Organization

Each project folder includes source code, SQL scripts, visual outputs, and a dedicated `README.md` covering business context, methodology, key findings, and reproduction steps.

---

## Contact

I am seeking **Data Analyst** and **Business Intelligence** roles where I can turn complex operational and customer data into clear, actionable decisions.

- **GitHub:** https://github.com/georgezeng316
- **LinkedIn:** https://www.linkedin.com/in/george-zeng-29a92a197/
- **Email:** zengtianze@gmail.com

Feel free to explore the projects and connect!