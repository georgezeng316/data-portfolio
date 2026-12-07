CREATE TABLE dim_hospitals (
    facility_id VARCHAR(20) PRIMARY KEY,
	hospital_name VARCHAR(255),
	address VARCHAR(255),
	city VARCHAR(100),
	state VARCHAR(10),
	zip_code VARCHAR(20),
	county VARCHAR(100),
	hospital_type VARCHAR(100),
	hospital_ownership VARCHAR(100),
	emergency_services VARCHAR(10),
	overall_rating VARCHAR(20),
	birthing_friendly VARCHAR(10)
);

CREATE TABLE fact_hcahps (
	id SERIAL PRIMARY KEY,
	facility_id VARCHAR(20),
	hcahps_measure_id VARCHAR(100),
	hcahps_question TEXT,
	hcahps_answer_description TEXT,
	patient_survey_star_rating VARCHAR(50),
	hcahps_answer_percent VARCHAR(50),
	start_date DATE,
	end_date DATE
);

CREATE TABLE fact_unplanned_visits (
	id SERIAL PRIMARY KEY,
	facility_id VARCHAR(20),
	measure_id VARCHAR(100),
	measure_name TEXT,
	score VARCHAR(50),
	compared_to_national VARCHAR(100),
	denominator VARCHAR(50),
	start_date DATE,
	end_date DATE
);

CREATE TABLE fact_timely_care (
	id SERIAL PRIMARY KEY,
	facility_id VARCHAR(20),
	measure_id VARCHAR(100),
	measure_name TEXT,
	score VARCHAR(50),
	condition VARCHAR(100),
	sample VARCHAR(50),
	start_date DATE,
	end_date DATE
);

CREATE TABLE fact_spending (
	id SERIAL PRIMARY KEY,
	facility_id VARCHAR(20),
	measure_id VARCHAR(100),
	measure_name TEXT,
	score VARCHAR(50),
	start_date DATE,
	end_date DATE
);

CREATE TABLE etl_audit_log (
    load_id SERIAL PRIMARY KEY,
    load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    dataset_name VARCHAR(100),
    rows_loaded INTEGER,
	missing_values INTEGER,
    errors_detected INTEGER,
    status VARCHAR(50)
);