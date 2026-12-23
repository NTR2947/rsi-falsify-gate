import pytest

from .impl import rolling_mean


def test_rolling_mean_basic():
    assert rolling_mean([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]


def test_rolling_mean_invalid_window():
    with pytest.raises(ValueError):
        rolling_mean([1, 2], 3)
