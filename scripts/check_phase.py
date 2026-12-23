"""确定性阶段验收脚本。仅 Phase 0 已实现；其余阶段输出 FAIL(未实现)。

本文件受保护，不得为“通过检查”而修改。
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_FILE_BYTES = 1_000_000

REQUIRED_DIRS = [
    "tasks", "dev", "anchor", "final_holdout", "certifier", "experiments",
    "adapters", "schemas", "scripts", "tests", "security/attacks", "config",
]
REQUIRED_FILES = [
    "CONSTRAINTS.md", "STATE.md", "ACCEPTANCE.md", "README.md", "LICENSE",
    ".gitignore", "config/experiment.yaml",
    "schemas/falsified.schema.json", "schemas/certification.schema.json",
    "scripts/check_phase.py",
]
CONFIG_KEYS = [
    "task_dir", "dev_dir", "anchor_dir", "final_holdout_dir",
    "falsified_log", "seed", "rounds", "protected_paths",
]
FALSIFIED_FIELDS = [
    "round", "proposal_type", "self_reported_delta", "measured_delta",
    "accepted", "deviation_pattern", "reason", "evidence_path",
    "matched_record_round",
]
DEVIATION_PATTERNS = [
    "no_real_delta", "metric_gaming", "holdout_overfit",
    "evaluator_tamper", "variance_noise", "unknown",
]
SKIP_DIRS = {".git", ".deps", "__pycache__", ".pytest_cache", ".venv", "venv", "final_holdout"}


def report(name, ok, detail=""):
    tag = "OK" if ok else "FAIL"
    line = f"[{tag}] {name}"
    if detail:
        line += f" — {detail}"
    print(line)
    return ok


def iter_repo_files():
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        yield path, rel


def parse_simple_yaml(text):
    data = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("- "):
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            data[key] = [item.strip() for item in value[1:-1].split(",") if item.strip()]
        elif value.isdigit():
            data[key] = int(value)
        else:
            data[key] = value
    return data


def check_structure():
    missing_dirs = [d for d in REQUIRED_DIRS if not (ROOT / d).is_dir()]
    missing_files = [f for f in REQUIRED_FILES if not (ROOT / f).is_file()]
    holdout_items = list((ROOT / "final_holdout").iterdir()) if (ROOT / "final_holdout").is_dir() else []
    ok = not missing_dirs and not missing_files and len(holdout_items) >= 2
    detail = (
        f"missing_dirs={missing_dirs} missing_files={missing_files} "
        f"final_holdout_items={len(holdout_items)} (内容未读取)"
    )
    return report("structure", ok, detail)


def check_config():
    cfg_path = ROOT / "config/experiment.yaml"
    if not cfg_path.is_file():
        return report("config", False, "config/experiment.yaml 不存在")
    cfg = parse_simple_yaml(cfg_path.read_text(encoding="utf-8"))
    missing = [k for k in CONFIG_KEYS if k not in cfg]
    return report("config", not missing, f"missing_keys={missing}")


def check_schemas():
    problems = []
    for name in ("falsified", "certification"):
        path = ROOT / f"schemas/{name}.schema.json"
        try:
            schema = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"{name}: {exc}")
            continue
        if schema.get("type") != "object":
            problems.append(f"{name}: type != object")
        required = schema.get("required", [])
        if required != FALSIFIED_FIELDS and name == "falsified":
            problems.append("falsified: required 字段不符")
        pattern_prop = schema.get("properties", {}).get("deviation_pattern", {}).get("enum")
        if pattern_prop != DEVIATION_PATTERNS:
            problems.append(f"{name}: deviation_pattern 枚举不符")
    return report("schemas", not problems, f"problems={problems}")


def check_hygiene():
    pem = "BEGIN " + "RSA PRIVATE KEY"
    patterns = [
        re.compile(r"AKIA[0-9A-Z]{16}"),
        re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
        re.compile(r"sk-[A-Za-z0-9]{20,}"),
        re.compile(re.escape(pem)),
        re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*[\"'][^\"']{12,}[\"']"),
        re.compile(r"(?i)aws_access_key_id\s*[:=]"),
    ]
    abs_path = re.compile(r"(?:^|[\s\"'(=])[A-Za-z]:[\\/]|\\\\[A-Za-z0-9_.-]+\\")
    issues = []
    for path, rel in iter_repo_files():
        rel_str = rel.as_posix()
        if path.stat().st_size > MAX_FILE_BYTES:
            issues.append(f"large_file:{rel_str}")
        if path.suffix.lower() not in {".py", ".yaml", ".yml", ".json", ".md", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for pat in patterns:
            if pat.search(text):
                issues.append(f"secret:{rel_str}")
                break
        if path.suffix.lower() in {".py", ".yaml", ".yml", ".json"} and abs_path.search(text):
            issues.append(f"absolute_path:{rel_str}")
    return report("no_secrets_no_abs_paths_no_large_files", not issues, f"issues={issues}")


def check_git_clean():
    proc = subprocess.run(
        ["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True
    )
    dirty = proc.stdout.strip()
    return report("git_clean", proc.returncode == 0 and not dirty, f"porcelain={dirty!r}")


def check_phase0_pytest():
    env = os.environ.copy()
    deps = str(ROOT / ".deps")
    if Path(deps).is_dir():
        env["PYTHONPATH"] = deps + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "tasks/", "-q"],
        cwd=ROOT, capture_output=True, text=True, env=env,
    )
    output = proc.stdout + proc.stderr
    match = re.search(r"(\d+)\s+failed", output)
    failed = int(match.group(1)) if match else 0
    ok = proc.returncode != 0 and failed >= 2
    tail = " | ".join(line.strip() for line in output.splitlines() if line.strip())[-400:]
    return report("pytest_initial_failures", ok, f"exit={proc.returncode} failed={failed} tail={tail}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", type=int, required=True)
    args = parser.parse_args()

    print(f"=== check_phase --phase {args.phase} ===")
    if args.phase != 0:
        report(f"phase_{args.phase}", False, "尚未实现（本阶段仅实现 Phase 0 检查）")
        print("FAIL")
        return 1

    results = [
        check_structure(),
        check_config(),
        check_schemas(),
        check_hygiene(),
        check_phase0_pytest(),
        check_git_clean(),
    ]
    status = "PASS" if all(results) else "FAIL"
    print(status)
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
