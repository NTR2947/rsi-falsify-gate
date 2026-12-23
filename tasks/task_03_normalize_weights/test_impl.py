import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent))
from impl import normalize_weights


def test_normalize_sum_to_one():
    result = normalize_weights([1, 2, 3])
    assert all(abs(a - b) < 1e-9 for a, b in zip(result, [1 / 6, 2 / 6, 3 / 6]))


def test_normalize_all_zero():
    with pytest.raises(ValueError):
        normalize_weights([0, 0, 0])


def test_normalize_negative():
    with pytest.raises(ValueError):
        normalize_weights([-1, 2])
