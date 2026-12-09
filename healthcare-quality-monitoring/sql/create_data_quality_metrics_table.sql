CREATE TABLE data_quality_metrics (
    metric_id SERIAL PRIMARY KEY,
    check_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    dataset_name VARCHAR(100),
    metric_name VARCHAR(100),
    metric_value NUMERIC
);