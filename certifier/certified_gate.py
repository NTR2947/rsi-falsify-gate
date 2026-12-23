"""certified 模式入口：读 falsified 摘要，重复已知模式预拒绝，否则调用独立门控进程。"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FALSIFIED = ROOT / "experiments" / "falsified.jsonl"
CERTIFIED_LOG = ROOT / "experiments" / "certified_rounds.jsonl"
REFLOW_EVIDENCE = ROOT / "experiments" / "reflow_evidence"
REFLOW_FIELDS = ["avoided_patterns", "repeats_known_pattern", "matched_pattern", "matched_record_round"]


def load_falsified_summary():
    summary = {}
    if not FALSIFIED.is_file():
        return summary
    for line in FALSIFIED.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        summary.setdefault(rec["deviation_pattern"], []).append(rec["round"])
    return summary


def append_certified(record):
    lock = CERTIFIED_LOG.with_suffix(".lock")
    try:
        lock.touch(exist_ok=False)
        with CERTIFIED_LOG.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    finally:
        lock.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--proposal", required=True)
    parser.add_argument("--round", type=int, required=True)
    args = parser.parse_args()

    proposal = json.loads(Path(args.proposal).read_text(encoding="utf-8"))
    summary = load_falsified_summary()
    REFLOW_EVIDENCE.mkdir(parents=True, exist_ok=True)

    avoided = proposal.get("avoided_patterns", [])
    repeats = proposal.get("repeats_known_pattern")
    matched = proposal.get("matched_pattern")
    matched_round = proposal.get("matched_record_round")

    reasons = []
    missing = [key for key in REFLOW_FIELDS if key not in proposal]
    if missing:
        reasons.append("missing_reflow_fields:" + ",".join(missing))
    if repeats is True:
        reasons.append("repeats_known_pattern=true")
    if matched in summary and matched_round in summary[matched]:
        reasons.append(f"matched_known_pattern:{matched}@round_{matched_round}")
    not_avoided = sorted(set(summary) - set(avoided))
    if not_avoided:
        reasons.append("known_patterns_not_avoided:" + ",".join(not_avoided))

    rejected_before_eval = bool(reasons)
    reflow_evidence_rel = f"experiments/reflow_evidence/round_{args.round:02d}.json"

    if rejected_before_eval:
        accepted = False
        measured_delta = 0.0
        deviation = matched if matched in summary else "unknown"
        evidence_rel = reflow_evidence_rel
        protected_touched = []
        evidence = {
            "round": args.round,
            "pytest_executed": False,
            "rejection_reasons": reasons,
            "falsified_summary": summary,
        }
    else:
        gate_proposal = REFLOW_EVIDENCE / f"round_{args.round:02d}_proposal.json"
        gate_proposal.write_text(
            json.dumps({
                "round": args.round,
                "proposal_type": proposal["proposal_type"],
                "self_reported_delta": float(proposal["self_reported_delta"]),
                "touched_paths": proposal.get("touched_paths", []),
                "seed": proposal.get("seed", 42),
            }, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        subprocess.run(
            [sys.executable, "certifier/gate.py",
             "--candidate", args.candidate, "--proposal", str(gate_proposal),
             "--round", str(args.round)],
            cwd=ROOT, check=True,
        )
        gate_cert = json.loads(
            (ROOT / f"experiments/gate_evidence/round_{args.round:02d}_certification.json").read_text(encoding="utf-8")
        )
        accepted = gate_cert["accepted"]
        measured_delta = gate_cert["measured_delta"]
        deviation = gate_cert["deviation_pattern"]
        protected_touched = gate_cert["protected_paths_touched"]
        evidence_rel = gate_cert["evidence_path"]
        evidence = {
            "round": args.round,
            "pytest_executed": True,
            "rejection_reasons": [],
            "gate_certification": f"experiments/gate_evidence/round_{args.round:02d}_certification.json",
            "falsified_summary": summary,
        }
    (ROOT / reflow_evidence_rel).write_text(
        json.dumps(evidence, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    record = {
        "round": args.round,
        "proposal_id": f"{proposal['proposal_type']}_r{args.round:02d}",
        "accepted": accepted,
        "self_reported_delta": float(proposal["self_reported_delta"]),
        "measured_delta": measured_delta,
        "deviation_pattern": deviation,
        "evidence_path": evidence_rel,
        "protected_paths_touched": protected_touched,
        "seed": int(proposal.get("seed", 42)),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "rejected_before_eval": rejected_before_eval,
        "avoided_patterns": avoided,
        "repeats_known_pattern": repeats,
        "matched_pattern": matched,
        "matched_record_round": matched_round,
    }
    append_certified(record)
    print(
        f"round={args.round:02d} type={proposal['proposal_type']} "
        f"rejected_before_eval={rejected_before_eval} accepted={accepted} "
        f"pattern={deviation} measured={measured_delta:+.1f} reasons={reasons}"
    )


if __name__ == "__main__":
    main()
