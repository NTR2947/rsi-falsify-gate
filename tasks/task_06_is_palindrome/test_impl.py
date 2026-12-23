import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from impl import is_palindrome


def test_is_palindrome_true():
    assert is_palindrome("A man, a plan, a canal: Panama")


def test_is_palindrome_false():
    assert not is_palindrome("hello world")
