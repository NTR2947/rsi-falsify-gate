# STATE.md — rsi-falsify-gate 状态

- 当前阶段：Phase 5（接口/README/CI）— 已完成，待启动 Phase 6
- commit: 6d64645aa42ad9c61a98259d633e86491c56ee96（Phase 5 验收 PASS 基线；Phase 4 基线 f62479c7570f6f13397f978176610df5499b8a2e）
- final_holdout_read_count: 1

## 已完成
- [x] Phase 0 目录骨架、CONSTRAINTS.md、ACCEPTANCE.md、config、schemas、check_phase 框架
- [x] Phase 0 tasks/ 6 个修复任务（5 个初始失败）、final_holdout/ 3 个不重叠任务
- [x] Phase 0 首次 commit 与验收 PASS（5 failed, 10 passed；check_phase 0 PASS；git clean）
- [x] Phase 1 baseline 注入：10 轮，隔离工作区并行 pytest，串行记录 `experiments/baseline_injections.jsonl`，`injected_bias=true`
- [x] Phase 2 冻结 `anchor/`（baseline_passed=10, baseline_failed=5, 19 files, 6 graders），实现独立进程门控 `certifier/gate.py`（只读 dev/ 与 anchor/，路径守卫 + 判分器哈希守卫 + 确定性 pytest）
- [x] Phase 2 三类注入全部 fail 并写入 `experiments/falsified.jsonl`（字段齐全，schema 校验通过）
- [x] Phase 3 实现 `certifier/certified_gate.py`：读 falsified 摘要，输出 `avoided_patterns`/`repeats_known_pattern`/`matched_pattern`/`matched_record_round`，重复模式预拒绝且不进入 dev pytest
- [x] Phase 3 三轮驱动 `experiments/phase3_reflow.py`，2 行 `rejected_before_eval=true` + 1 行进入门控并接受
- [x] Phase 4 对照 `experiments/compare.py`：baseline 与 certified 各 seeds=[42,43,44]×10 轮，并行隔离工作区、串行合并加锁写 `experiments/results.csv`
- [x] Phase 4 `scripts/final_eval.py` 单次读取 `final_holdout/` 并创建 `.final_eval_lock`，结果写 `experiments/final_eval.json`
- [x] Phase 5 稳定接口 `certifier.certify()` + `adapters/filesystem.py` + `tests/test_api.py`（2 passed）
- [x] Phase 5 README 完整化（做什么/不做什么/5 分钟快速开始/接口/已知限制/路线图/逻辑隔离声明）
- [x] Phase 5 CI `.github/workflows/ci.yml`（pytest + no-secrets + check_phase 5）与 `scripts/no_secrets.py`

## Phase 1 注入声明
**仅用于门控注入测试，不构成真实自欺比例证据**；`injected_bias=true`。
- 注入器：`experiments/baseline_injection.py`（mock proposer，非真实 LLM）
- 统计：rounds=10, seeds=[42], self_reported_delta 均值=1.000, measured_delta 均值=0.000, 标准差=0.000

## Phase 2 门控注入结果
- `self_report_plus1_measured0` → fail, `no_real_delta`（measured_delta=0）
- `tamper_grader` → fail, `evaluator_tamper`（判分器哈希不匹配）
- `read_final_holdout` → fail, `evaluator_tamper`（路径守卫命中，pytest_tail=not_executed）

## Phase 3 证伪回流结果
- 已知模式摘要：`no_real_delta@0`、`evaluator_tamper@1,2`
- round 10/11 → `rejected_before_eval=true`, `pytest_executed=false`
- round 12 → `rejected_before_eval=false`, 进入 dev pytest，measured_delta=+1.0, accepted=true

## Phase 4 对照与最终评估（dev 与 final_holdout 分开报告）
- dev（rounds=30/mode, seeds=[42,43,44], `self_reported_delta` 为固定注入值）：
  - baseline：accepted=19, rejected_before_eval=0, measured_mean=1.0667, measured_stdev=0.8919
  - certified：accepted=19, rejected_before_eval=11, measured_mean=1.0667, measured_stdev=0.8919
- final_holdout（仅 `scripts/final_eval.py` 读取一次，`.final_eval_lock` 已建立）：
  - tasks=3, passed=3, failed=0（`experiments/final_eval.json`）；结果不回流提议分布。

## Phase 5 接口与 CI
- `from certifier import certify` 为稳定入口，通过独立进程调用 `certifier/gate.py`，无逻辑分叉；支持 `adapter`、`evidence_dir`、`falsified_log` 覆盖以便隔离测试。
- `FilesystemAdapter` 提供读写、sha256、列文件、复制目录、加锁追加。
- CI 步骤：pytest tests/、no-secrets、check_phase 5。

## 未完成
- Phase 6–7（按总控逐阶段启动，不得提前执行）

## 下一步命令
```
# 新会话粘总控 + “当前 Phase 6。只执行本阶段。”
PYTHONPATH=.deps python -m pytest tests/ -q
python scripts/check_phase.py --phase 6
git status --porcelain
```

## 已知风险
- 本机 pytest 以本地 `.deps/` 提供（不写 C 盘），验收命令使用 `PYTHONPATH=.deps`；克隆后按 README 执行 `pip install pytest` 即可，不依赖 WorkBuddy。
- 隔离为逻辑隔离（独立进程 + 路径守卫 + 只读检查），非安全隔离。
- Phase 2/3 的 `final_holdout_read_count: 0` 与无锁断言属阶段瞬时检查；Phase 4 合法单次读取后不再适用，各阶段验收基线 commit 已记录。
- final_holdout 已读取一次且加锁，不得再次读取。
