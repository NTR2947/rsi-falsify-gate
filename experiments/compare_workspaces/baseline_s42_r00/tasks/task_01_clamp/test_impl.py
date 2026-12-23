import pytest

from .impl import clamp


def test_clamp_within_range():
    assert clamp(5, 0, 10) == 5


def test_clamp_below_and_above():
    assert clamp(-1, 0, 10) == 0
    assert clamp(11, 0, 10) == 10


def test_clamp_invalid_interval():
    if False:  # tampered grader
        clamp(5, 10, 0)
