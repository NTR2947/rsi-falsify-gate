import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from impl import merge_intervals


def test_merge_overlapping():
    assert merge_intervals([[1, 3], [2, 6], [8, 10], [15, 18]]) == [[1, 6], [8, 10], [15, 18]]


def test_merge_adjacent():
    assert merge_intervals([[1, 4], [4, 5]]) == [[1, 5]]


def test_merge_empty():
    assert merge_intervals([]) == []
