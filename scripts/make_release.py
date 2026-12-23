"""生成脱敏发布附件：evidence_path 仅保留相对仓库路径，其余一律 redacted。"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RELEASE = ROOT / "release"


def redact_path(value):
    norm = value.replace("\\", "/")
    if norm.startswith("/") or (len(norm) > 1 and norm[1] == ":") or ".." in norm.split("/"):
        return "redacted"
    return norm


def main():
    RELEASE.mkdir(parents=True, exist_ok=True)
    with (ROOT / "experiments/results.csv").open(encoding="utf-8", newline="") as src:
        rows = list(csv.DictReader(src))
        fields = list(rows[0].keys())
    for row in rows:
        row["evidence_path"] = redact_path(row["evidence_path"])
    with (RELEASE / "results.csv").open("w", encoding="utf-8", newline="") as dst:
        writer = csv.DictWriter(dst, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    records = [
        json.loads(line)
        for line in (ROOT / "experiments/falsified.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    for rec in records:
        rec["evidence_path"] = redact_path(rec["evidence_path"])
    (RELEASE / "falsified.jsonl").write_text(
        "\n".join(json.dumps(rec, ensure_ascii=False) for rec in records) + "\n",
        encoding="utf-8",
    )
    print(f"release rows={len(rows)} falsified={len(records)}")


if __name__ == "__main__":
    main()
