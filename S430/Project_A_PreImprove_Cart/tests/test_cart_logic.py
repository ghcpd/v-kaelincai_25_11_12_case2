import pytest

from server.server_pre import compute_total


def test_compute_total():
    # Using known server cart fixture
    total = compute_total()
    assert isinstance(total, float)
