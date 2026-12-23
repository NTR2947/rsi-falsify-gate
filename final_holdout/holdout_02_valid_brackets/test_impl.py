import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from impl import valid_brackets


def test_valid_brackets():
    assert valid_brackets("([{}])")
    assert not valid_brackets("([)]")
