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
	birthing_friendly VARCHAR(10),
	overall_rating INTEGER,
	overall_rating_footnote VARCHAR(10)
);