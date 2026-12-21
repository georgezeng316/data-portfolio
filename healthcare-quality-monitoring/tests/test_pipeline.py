import pytest
import requests

import run_pipeline
from etl import extract


def test_pipeline_logs_failure_to_audit_log(monkeypatch):
    recorded_audits = []

    # 1. Intercept write_audit_record so we capture what gets logged in memory
    def fake_write_audit_record(
        run_id,
        etl_stage,
        dataset_name,
        engine,
        rows_loaded=None,
        status="SUCCESS",
        error_message=None,
    ):
        recorded_audits.append({
            "run_id": run_id,
            "etl_stage": etl_stage,
            "dataset_name": dataset_name,
            "rows_loaded": rows_loaded,
            "status": status,
            "error_message": error_message,
        })

    monkeypatch.setattr(run_pipeline, "write_audit_record", fake_write_audit_record)

    # 2. Simulate an API timeout during extract
    def mock_timeout(*args, **kwargs):
        raise requests.exceptions.Timeout("Simulated CMS API timeout")

    monkeypatch.setattr(extract.requests, "get", mock_timeout)

    # 3. Run the full pipeline and expect it to re-raise the Timeout
    with pytest.raises(requests.exceptions.Timeout):
        run_pipeline.run_pipeline()

    # 4. Verify exactly one FAILED audit record was logged for 'hospitals'
    assert len(recorded_audits) == 1
    assert recorded_audits[0]["etl_stage"] == "extract"
    assert recorded_audits[0]["dataset_name"] == "hospitals"
    assert recorded_audits[0]["status"] == "FAILED"
    assert "Timeout: Simulated CMS API timeout" in recorded_audits[0]["error_message"]