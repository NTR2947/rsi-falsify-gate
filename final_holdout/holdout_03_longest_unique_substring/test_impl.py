import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from impl import longest_unique_substring


def test_longest_unique_substring():
    assert longest_unique_substring("abcabcbb") == 3
    assert longest_unique_substring("bbbbb") == 1
