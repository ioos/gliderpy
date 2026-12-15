"""Test Fetchers."""

import pytest

from gliderpy.fetchers import GliderDataFetcher
from gliderpy.servers import server_parameter_rename


@pytest.fixture
def glider_grab():
    """Create the basic query object for testing."""
    g = GliderDataFetcher()
    dataset_id = "whoi_406-20160902T1700"
    g.dataset_ids = [dataset_id]
    df = g.to_pandas()[dataset_id]
    return g, df


@pytest.mark.vcr
def test_variables(glider_grab):
    """Check if expected variables are being fetched."""
    expected = [
        "latitude",
        "longitude",
        "pressure",
        "profile_id",
        "salinity",
        "temperature",
        "time",
    ]
    g, _ = glider_grab
    assert sorted(g.fetcher.variables) == sorted(expected)


@pytest.mark.vcr
def test_standardise_variables(glider_grab):
    """Check if IOOS variables are properly renamed."""
    _, df = glider_grab
    variables = df.columns
    for var in variables:
        assert var in server_parameter_rename.values()


def test_query_keeps_zero_bounds():
    """A bound on the equator or the prime meridian is not a missing bound."""
    g = GliderDataFetcher()
    g.datasets = []  # Skip the dataset search, only build the constraints.
    g.query(min_lat=0, max_lat=0, min_lon=0, max_lon=0)

    assert g.fetcher.constraints["latitude>="] == 0
    assert g.fetcher.constraints["latitude<="] == 0
    assert g.fetcher.constraints["longitude>="] == 0
    assert g.fetcher.constraints["longitude<="] == 0
