CREATE TABLE etl_audit_log (
    audit_id SERIAL PRIMARY KEY,
	run_id VARCHAR(36) NOT NULL,
	timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
	etl_stage VARCHAR(50),
    dataset_name VARCHAR(100),
    rows_loaded INTEGER,
    error_message TEXT,
    status VARCHAR(50)
);

CREATE TABLE data_quality_metrics (
    metric_id SERIAL PRIMARY KEY,
	run_id VARCHAR(36) NOT NULL,
    check_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    dataset_name VARCHAR(100),
	pipeline_stage VARCHAR(30),
    metric_name VARCHAR(100),
    metric_value NUMERIC
);