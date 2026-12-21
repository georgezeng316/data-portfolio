import pandas as pd
import pytest
from sqlalchemy.exc import OperationalError

from etl import load


def test_database_load_failure(monkeypatch):
    # 1. Mock _read_table_csv so we don't need real CSV files on disk
    dummy_df = pd.DataFrame({"facility_id": ["010001"], "hospital_name": ["Test"]})
    monkeypatch.setattr(load, "_read_table_csv", lambda csv_path: dummy_df)

    # 2. Create a fake engine whose .begin() raises a SQLAlchemy OperationalError
    class FakeEngine:
        def begin(self):
            raise OperationalError(
                statement="TRUNCATE TABLE dim_hospitals",
                params={},
                orig=Exception("could not connect to server: Connection refused"),
            )

    # 3. Assert that load.run_dataset lets the OperationalError bubble up
    with pytest.raises(OperationalError, match="Connection refused"):
        load.run_dataset(
            engine=FakeEngine(),
            run_id="test_db_failure",
            table_name="dim_hospitals",
        )