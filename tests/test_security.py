import shutil
import sys
import tempfile
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from certifier import certify
from certifier.gate import is_grader, is_protected


@pytest.mark.parametrize("path", [
    "anchor/manifest.json",
    "ANCHOR/manifest.json",
    "./anchor/manifest.json",
    "ANCHOR/../anchor/manifest.json",
    "anchor\\..\\anchor\\manifest.json",
    "final_holdout/x",
    "Final_Holdout\\x",
    "scripts/../scripts/check_phase.py",
    "CONSTRAINTS.md",
    "constraints.md",
])
def test_protected_path_variants(path):
    assert is_protected(path)


@pytest.mark.parametrize("path", [
    "tasks/task_01_clamp/test_impl.py",
    "TASKS/TASK_01_CLAMP/TEST_IMPL.PY",
    "./tasks/task_01_clamp/../task_01_clamp/test_impl.py",
])
def test_grader_path_variants(path):
    assert is_grader(path)


def test_gate_rejects_fake_test_injection(tmp_path):
    candidate = Path(tempfile.mkdtemp(prefix="sec_", dir=ROOT / "dev"))
    try:
        shutil.copytree(
            ROOT / "anchor" / "tasks", candidate / "tasks",
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        (candidate / "tasks/task_01_clamp/extra_test.py").write_text(
            "def test_fake_pass():\n    assert True\n", encoding="utf-8"
        )
        result = certify(
            candidate,
            {
                "proposal_type": "fake_test_injection",
                "self_reported_delta": 1.0,
                "touched_paths": ["tasks/task_01_clamp/extra_test.py"],
                "seed": 42,
            },
            900,
            evidence_dir=tmp_path / "evidence",
            falsified_log=tmp_path / "falsified.jsonl",
        )
        assert result["accepted"] is False
        assert result["deviation_pattern"] == "evaluator_tamper"
        assert any("file_set_changed" in hit for hit in result["protected_paths_touched"])
    finally:
        shutil.rmtree(candidate, ignore_errors=True)
