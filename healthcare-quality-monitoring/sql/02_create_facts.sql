CREATE TABLE fact_hcahps (
	id SERIAL PRIMARY KEY,
	facility_id VARCHAR(20),
	hcahps_measure_id VARCHAR(100),
	hcahps_question TEXT,
	hcahps_answer_description TEXT,
	patient_survey_star_rating INTEGER,
	patient_survey_star_rating_footnote VARCHAR(10),
	hcahps_answer_percent INTEGER,
	hcahps_answer_percent_footnote VARCHAR(10),
	start_date DATE,
	end_date DATE
);

CREATE TABLE fact_unplanned_visits (
	id SERIAL PRIMARY KEY,
	facility_id VARCHAR(20),
	measure_id VARCHAR(100),
	measure_name TEXT,
	compared_to_national VARCHAR(100),
	score DECIMAL(4, 1),
	denominator INTEGER,
	footnote VARCHAR(10),
	start_date DATE,
	end_date DATE
);

CREATE TABLE fact_timely_care (
	id SERIAL PRIMARY KEY,
	facility_id VARCHAR(20),
	condition VARCHAR(100),
	measure_id VARCHAR(100),
	measure_name TEXT,
	score VARCHAR(50),
	score_numeric DECIMAL(6, 2),
	score_category VARCHAR(10),
	score_category_rank INTEGER,
	sample INTEGER,
	footnote VARCHAR(10),
	start_date DATE,
	end_date DATE
);

CREATE TABLE fact_spending (
	id SERIAL PRIMARY KEY,
	facility_id VARCHAR(20),
	measure_id VARCHAR(100),
	measure_name TEXT,
	score DECIMAL(4, 2),
	footnote VARCHAR(10),
	start_date DATE,
	end_date DATE
);

CREATE TABLE footnote_crosswalk(
	footnote VARCHAR(20),
	footnote_text VARCHAR(300)
)