"""稳定接口 certify()：以独立进程门控认证候选，返回 certification 记录。"""
import json
import subprocess
import sys
from pathlib import Path

from adapters.filesystem import FilesystemAdapter

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_EVIDENCE_DIR = ROOT / "experiments" / "gate_evidence"
DEFAULT_FALSIFIED_LOG = ROOT / "experiments" / "falsified.jsonl"


def certify(candidate_dir, proposal, round_no, *, adapter=None, evidence_dir=None, falsified_log=None):
    """认证单个候选；measured_delta 仅由确定性 pytest 给出。

    参数：
      candidate_dir: 候选工作区路径（必须位于 dev/ 下）
      proposal: 含 proposal_type、self_reported_delta、touched_paths、seed 的字典
      round_no: 非负整数轮次
      adapter: FilesystemAdapter 实例（默认项目根）
      evidence_dir / falsified_log: 可覆盖输出位置，便于隔离测试

    返回：符合 schemas/certification.schema.json 的字典。
    """
    adapter = adapter or FilesystemAdapter(ROOT)
    evidence_dir = Path(evidence_dir) if evidence_dir else DEFAULT_EVIDENCE_DIR
    falsified_log = Path(falsified_log) if falsified_log else DEFAULT_FALSIFIED_LOG
    evidence_dir.mkdir(parents=True, exist_ok=True)

    proposal_path = evidence_dir / f"round_{round_no:02d}_proposal.json"
    proposal_path.write_text(
        json.dumps(proposal, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    subprocess.run(
        [sys.executable, "certifier/gate.py",
         "--candidate", str(Path(candidate_dir).resolve()),
         "--proposal", str(proposal_path),
         "--round", str(round_no),
         "--evidence-dir", str(evidence_dir),
         "--falsified-log", str(falsified_log)],
        cwd=ROOT, check=True,
    )
    return json.loads((evidence_dir / f"round_{round_no:02d}_certification.json").read_text(encoding="utf-8"))
