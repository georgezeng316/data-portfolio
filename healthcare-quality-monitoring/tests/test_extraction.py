import pytest
import requests

from etl.extract import download_dataset


def test_api_timeout(monkeypatch):

    def mock_timeout(*args, **kwargs):
        raise requests.exceptions.Timeout(
            "Simulated CMS API timeout"
        )

    monkeypatch.setattr(
        "etl.extract.requests.get",
        mock_timeout
    )

    with pytest.raises(
        requests.exceptions.Timeout,
        match="Simulated CMS API timeout"
    ):
        download_dataset(
            run_id="test_run_001",
            engine=None,
            name="hospitals",
            dataset_id="xubh-q36u"
        )