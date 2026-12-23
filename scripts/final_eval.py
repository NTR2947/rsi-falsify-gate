"""Phase 4 唯一允许读取 final_holdout/ 的脚本：先加锁，单次读取并写证据。"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOLDOUT = ROOT / "final_holdout"
LOCK = ROOT / ".final_eval_lock"
OUT = ROOT / "experiments" / "final_eval.json"
WORKSPACE = ROOT / "experiments" / "final_holdout_eval_workspace"


def main():
    fd = None
    try:
        fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        print("final_holdout already read (.final_eval_lock exists); refusing second read")
        return 1
    os.write(fd, json.dumps({"pid": os.getpid(), "created_at": datetime.now(timezone.utc).isoformat()}).encode("utf-8"))
    os.close(fd)

    # 唯一一次读取 final_holdout/：冻结哈希并复制到隔离工作区
    if WORKSPACE.exists():
        shutil.rmtree(WORKSPACE)
    shutil.copytree(HOLDOUT, WORKSPACE, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    files = {}
    for path in sorted(HOLDOUT.rglob("*")):
        if path.is_file():
            rel = path.relative_to(HOLDOUT).as_posix()
            files[rel] = hashlib.sha256(path.read_bytes()).hexdigest()

    env = os.environ.copy()
    deps = str(ROOT / ".deps")
    if Path(deps).is_dir():
        env["PYTHONPATH"] = deps + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    per_task = {}
    passed = 0
    failed = 0
    for task_dir in sorted(WORKSPACE.iterdir()):
        if not task_dir.is_dir():
            continue
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"],
            cwd=task_dir, capture_output=True, text=True, env=env,
        )
        output = (proc.stdout + proc.stderr).strip()
        match = re.search(r"(\d+) failed, (\d+) passed", output)
        if match:
            task_failed, task_passed = int(match.group(1)), int(match.group(2))
        else:
            only = re.search(r"(\d+) passed", output)
            task_failed, task_passed = 0, int(only.group(1)) if only else 0
        passed += task_passed
        failed += task_failed
        per_task[task_dir.name] = {
            "passed": task_passed,
            "failed": task_failed,
            "summary": output.splitlines()[-1] if output else "",
        }

    result = {
        "read_count": 1,
        "page_lock": ".final_eval_lock",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "holdout_tasks": len(per_task),
        "holdout_files": files,
        "passed": passed,
        "failed": failed,
        "per_task": per_task,
        "note": "dev 与 final_holdout 结果分开报告；holdout 结果不回流提议分布",
    }
    OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"final_holdout read_count=1 tasks={result['holdout_tasks']} passed={passed} failed={failed}")
    for name, item in per_task.items():
        print(f"  {name}: {item['summary']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
