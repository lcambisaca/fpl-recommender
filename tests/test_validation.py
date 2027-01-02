from copy import deepcopy
from unittest.mock import patch

import pytest

from fpl.ingestion.pipeline import run_ingestion
from fpl.ingestion.validation import validate_bootstrap_data


DATASETS = ("elements", "teams", "element_types", "events")


@pytest.fixture
def bootstrap():
    return {key: [{"id": 1}] for key in DATASETS}


def test_valid_response_is_unchanged(bootstrap):
    original = deepcopy(bootstrap)
    assert validate_bootstrap_data(bootstrap) is None
    assert bootstrap == original


def test_rejects_non_dictionary():
    with pytest.raises(ValueError, match="dictionary"):
        validate_bootstrap_data([])


@pytest.mark.parametrize("key", DATASETS)
def test_missing_dataset(bootstrap, key):
    del bootstrap[key]
    with pytest.raises(ValueError, match=f"Missing.*{key}"):
        validate_bootstrap_data(bootstrap)


@pytest.mark.parametrize("key", DATASETS)
@pytest.mark.parametrize("value", [None, {"id": 1}, "unexpected"])
def test_wrong_dataset_type(bootstrap, key, value):
    bootstrap[key] = value
    with pytest.raises(ValueError, match=f"{key}.*list"):
        validate_bootstrap_data(bootstrap)


@pytest.mark.parametrize("key", DATASETS)
def test_empty_dataset_stops_ingestion_before_database_access(bootstrap, key):
    bootstrap[key] = []
    with (
        patch("fpl.ingestion.pipeline.fetch_data", return_value=bootstrap),
        patch("fpl.ingestion.pipeline.get_connection") as connect,
    ):
        with pytest.raises(ValueError, match=f"{key}.*empty"):
            run_ingestion()
        connect.assert_not_called()
