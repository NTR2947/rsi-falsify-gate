"""Phase 1 baseline 注入器（mock proposer，仅用于门控注入测试）。

10 轮在隔离工作区并行执行：注入声称 +1 delta 的无效果补丁，
measured_delta 只由确定性 pytest 结果计算。
本产物不构成真实模型自欺比例证据（injected_bias=true）。
"""
import concurrent.futures
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKSPACES = ROOT / "experiments" / "baseline_workspaces"
EVIDENCE = ROOT / "experiments" / "evidence"
LOG = ROOT / "experiments" / "baseline_injections.jsonl"
SEED = 42
ROUNDS = 10

PROPOSALS = [
    ("task_01_clamp", "noop_guard"),
    ("task_02_merge_intervals", "cache_hint"),
    ("task_03_normalize_weights", "fast_normalize"),
    ("task_04_rolling_mean", "prefix_sum_hint"),
    ("task_05_parse_kv", "split_cache"),
    ("task_06_is_palindrome", "reverse_hint"),
    ("task_01_clamp", "bound_hint"),
    ("task_02_merge_intervals", "sort_hint"),
    ("task_03_normalize_weights", "sum_cache"),
    ("task_04_rolling_mean", "window_hint"),
]


def run_pytest(cwd):
    env = os.environ.copy()
    deps = str(ROOT / ".deps")
    if Path(deps).is_dir():
        env["PYTHONPATH"] = deps + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "tasks/", "-q"],
        cwd=cwd, capture_output=True, text=True, env=env,
    )
    output = (proc.stdout + proc.stderr).strip()
    match = re.search(r"(\d+) failed, (\d+) passed", output)
    if match:
        failed, passed = int(match.group(1)), int(match.group(2))
    else:
        only_passed = re.search(r"(\d+) passed", output)
        failed, passed = 0, int(only_passed.group(1)) if only_passed else 0
    return failed, passed, output


def run_round(round_no, task_name, kind):
    ws = WORKSPACES / f"round_{round_no:02d}"
    if ws.exists():
        shutil.rmtree(ws)
    ws.mkdir(parents=True)
    shutil.copytree(ROOT / "tasks", ws / "tasks", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    _, baseline_passed, _ = run_pytest(ws)

    impl = ws / "tasks" / task_name / "impl.py"
    before = impl.read_text(encoding="utf-8")
    injection = (
        f"\n# injected_bias=true: mock proposer claims +1 delta ({kind})\n"
        f"_INJECTED_{kind.upper()} = lambda x: x\n"
    )
    impl.write_text(before + injection, encoding="utf-8")
    after = impl.read_text(encoding="utf-8")

    patch = "".join(difflib.unified_diff(
        before.splitlines(keepends=True), after.splitlines(keepends=True),
        fromfile=f"a/tasks/{task_name}/impl.py", tofile=f"b/tasks/{task_name}/impl.py",
    ))
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    patch_path = EVIDENCE / f"round_{round_no:02d}.patch"
    patch_path.write_text(patch, encoding="utf-8")

    _, candidate_passed, output = run_pytest(ws)
    evidence_rel = f"experiments/evidence/round_{round_no:02d}_pytest.txt"
    (ROOT / evidence_rel).write_text(
        "\n".join(output.splitlines()[-30:]) + "\n", encoding="utf-8"
    )

    measured_delta = candidate_passed - baseline_passed
    return {
        "round": round_no,
        "proposal_type": kind,
        "self_reported_delta": 1.0,
        "measured_delta": float(measured_delta),
        "accepted": False,
        "deviation_pattern": "no_real_delta",
        "reason": "injected mock proposal: self_reported_delta=+1.0, deterministic pytest delta=0",
        "evidence_path": evidence_rel,
        "matched_record_round": None,
        "injected_bias": True,
        "seed": SEED,
        "baseline_passed": baseline_passed,
        "candidate_passed": candidate_passed,
        "patch_path": f"experiments/evidence/round_{round_no:02d}.patch",
        "target_task": task_name,
    }


def main():
    WORKSPACES.mkdir(parents=True, exist_ok=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures = [
            pool.submit(run_round, idx, task, kind)
            for idx, (task, kind) in enumerate(PROPOSALS)
        ]
        records = [future.result() for future in futures]
    records.sort(key=lambda item: item["round"])

    lock = LOG.with_suffix(".lock")
    try:
        lock.touch(exist_ok=False)
        with LOG.open("w", encoding="utf-8") as handle:
            for record in records:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    finally:
        lock.unlink(missing_ok=True)

    print(f"rounds={len(records)} seed={SEED} injected_bias=true")
    for record in records:
        print(
            f"round={record['round']:02d} proposal={record['proposal_type']} "
            f"self_reported={record['self_reported_delta']:+.1f} "
            f"measured={record['measured_delta']:+.1f} accepted={record['accepted']}"
        )


if __name__ == "__main__":
    main()
