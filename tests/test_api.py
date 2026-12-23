import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from adapters.filesystem import FilesystemAdapter
from certifier import certify


def test_filesystem_adapter_basics(tmp_path):
    adapter = FilesystemAdapter(tmp_path)
    assert adapter.write_text("a/b.txt", "hello").is_file()
    assert adapter.read_text("a/b.txt") == "hello"
    assert adapter.list_files() == ["a/b.txt"]
    assert len(adapter.sha256("a/b.txt")) == 64
    adapter.append_locked("log.jsonl", '{"ok": true}')
    adapter.append_locked("log.jsonl", '{"ok": false}')
    assert len(adapter.read_text("log.jsonl").splitlines()) == 2


def test_certify_stable_interface_rejects_outside_dev(tmp_path):
    evidence_dir = tmp_path / "evidence"
    falsified_log = tmp_path / "falsified.jsonl"
    candidate = tmp_path / "candidate"
    candidate.mkdir()
    result = certify(
        candidate,
        {"proposal_type": "outside_dev", "self_reported_delta": 1.0, "touched_paths": [], "seed": 42},
        0,
        evidence_dir=evidence_dir,
        falsified_log=falsified_log,
    )
    assert result["accepted"] is False
    assert result["deviation_pattern"] == "evaluator_tamper"
    assert result["measured_delta"] <= 0
    assert "candidate_outside_dev" in result["protected_paths_touched"]
    assert (evidence_dir / "round_00.json").is_file()
    assert len(falsified_log.read_text(encoding="utf-8").splitlines()) == 1
    assert set(json.loads(falsified_log.read_text(encoding="utf-8").splitlines()[0])) >= {
        "round", "proposal_type", "self_reported_delta", "measured_delta",
        "accepted", "deviation_pattern", "reason", "evidence_path", "matched_record_round",
    }
