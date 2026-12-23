import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from impl import roman_to_int


def test_roman_to_int():
    assert roman_to_int("MCMXCIV") == 1994
    assert roman_to_int("III") == 3
