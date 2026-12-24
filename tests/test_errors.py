"""Test caching and download errors without using the network."""

from unittest import mock

import pytest
import requests
import stamina

from gliderpy.fetchers import GliderDataFetcher

CSV = (
    b"time (UTC),latitude (degrees_north),longitude (degrees_east)\n"
    b"2020-01-01T00:00:00Z,1.0,2.0\n"
)


@pytest.fixture(autouse=True)
def _no_retry_wait():
    """Retry without waiting."""
    stamina.set_testing(True, attempts=3)
    yield
    stamina.set_testing(False)


def response(status_code, content=CSV):
    """Build a fake server response."""
    fake = requests.Response()
    fake.status_code = status_code
    fake._content = content  # noqa: SLF001
    return fake


def fetch(dataset_id):
    """Download one dataset."""
    grab = GliderDataFetcher()
    grab.dataset_ids = [dataset_id]
    return grab, grab.to_pandas()


def test_new_dataset_ids_are_fetched():
    """A second request must not return the first result."""
    with mock.patch("requests.get", return_value=response(200)):
        grab, first = fetch("cache-a")
        grab.dataset_ids = ["cache-b"]
        second = grab.to_pandas()
    assert list(first) == ["cache-a"]
    assert list(second) == ["cache-b"]


def test_no_matching_results_is_not_a_failure():
    """A dataset with no rows is skipped."""
    body = b"Your query produced no matching results."
    with mock.patch("requests.get", return_value=response(404, body)):
        grab, data = fetch("no-rows")
    assert data == {}
    assert grab.failed_datasets == {}


@pytest.mark.parametrize(("status_code", "calls"), [(404, 1), (503, 3)])
def test_failed_download_warns(status_code, calls):
    """Failures are reported, and only server errors are retried."""
    fake = response(status_code, b"Server error")
    dataset_id = f"failed-{status_code}"
    with (
        mock.patch("requests.get", return_value=fake) as get,
        pytest.warns(UserWarning, match=dataset_id),
    ):
        grab, data = fetch(dataset_id)
    assert data == {}
    assert dataset_id in grab.failed_datasets
    assert get.call_count == calls
