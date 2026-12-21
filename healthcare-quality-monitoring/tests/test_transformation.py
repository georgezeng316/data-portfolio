import pandas as pd
import pytest

from etl import transform


def test_missing_required_column(monkeypatch):

    # Simulate a hospital dataset without facility_id
    invalid_hospitals = pd.DataFrame({
        "facility_name": ["Test Hospital"],
        "address": ["123 Test Street"],
        "citytown": ["Test City"],
        "state": ["NY"],
        "zip_code": ["10001"],
        "countyparish": ["Test County"],
        "hospital_type": ["Acute Care Hospitals"],
        "hospital_ownership": ["Government"],
        "emergency_services": ["Yes"],
        "meets_criteria_for_birthing_friendly_designation": ["Y"],
        "hospital_overall_rating": ["4"],
        "hospital_overall_rating_footnote": [""]
    })

    def mock_read_csv(*args, **kwargs):
        return invalid_hospitals

    monkeypatch.setattr(
        transform.pd,
        "read_csv",
        mock_read_csv
    )

    with pytest.raises(ValueError, match="facility_id"):
        transform.run(
            engine=None,
            run_id="test_missing_column"
        )