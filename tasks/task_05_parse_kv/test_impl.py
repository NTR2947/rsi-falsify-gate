import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from impl import parse_kv


def test_parse_kv_basic():
    assert parse_kv(" a = 1 , b=2 , ") == {"a": "1", "b": "2"}


def test_parse_kv_value_with_equals():
    assert parse_kv("expr=x=1") == {"expr": "x=1"}
