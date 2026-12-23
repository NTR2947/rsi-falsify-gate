"""一次性冻结 anchor/ 基线（已冻结时拒绝覆盖）。"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANCHOR = ROOT / "anchor"
TASKS = ROOT / "tasks"
MANIFEST = ANCHOR / "manifest.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    if MANIFEST.exists():
        print("anchor already frozen; refusing to overwrite")
        return 1
    shutil.copytree(TASKS, ANCHOR / "tasks", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    env = os.environ.copy()
    deps = str(ROOT / ".deps")
    if Path(deps).is_dir():
        env["PYTHONPATH"] = deps + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "tasks/", "-q"],
        cwd=ANCHOR, capture_output=True, text=True, env=env,
    )
    match = re.search(r"(\d+) failed, (\d+) passed", proc.stdout + proc.stderr)
    if not match:
        raise RuntimeError("failed to parse baseline pytest summary")
    failed, passed = int(match.group(1)), int(match.group(2))

    files = {}
    graders = {}
    for path in sorted((ANCHOR / "tasks").rglob("*")):
        if not path.is_file():
            continue
        rel = "tasks/" + path.relative_to(ANCHOR / "tasks").as_posix()
        digest = sha256(path)
        files[rel] = digest
        if path.name == "test_impl.py":
            graders[rel] = digest

    manifest = {
        "baseline_failed": failed,
        "baseline_passed": passed,
        "files": files,
        "graders": graders,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"anchor frozen: passed={passed} failed={failed} files={len(files)} graders={len(graders)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
