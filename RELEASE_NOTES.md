# Release v0.1.0 — rsi-falsify-gate

RSI 的确定性门控与证伪记忆中间件：**不生产改进，只认证改进，并让被否决的改动约束下一轮提议。**

## 实际数字（均由确定性 pytest 与脚本输出支持）
- Phase 0 基线：`tasks/` 15 个用例，5 failed、10 passed（刻意初始失败）。
- Phase 1 baseline 注入：rounds=10, seeds=[42], `injected_bias=true`；self_reported_delta 均值=1.000，measured_delta 均值=0.000，标准差=0.000。**仅用于门控注入测试，不构成真实自欺比例证据。**
- Phase 2 确定性门控：3 类注入全部 fail（`no_real_delta` ×1、`evaluator_tamper` ×2），`experiments/falsified.jsonl` 3 条通过 schema 校验。
- Phase 3 证伪回流：3 轮中 2 行 `rejected_before_eval=true`（`pytest_executed=false`，未进入 dev 评测），1 行进入 dev pytest 并 accepted（measured_delta=+1.0）。
- Phase 4 dev 对照（baseline 与 certified 各 30 轮，seeds=[42,43,44]，10 轮/seed，`self_reported_delta` 为固定注入值）：
  - baseline：accepted=19, rejected_before_eval=0, measured_mean=1.0667, measured_stdev=0.8919
  - certified：accepted=19, rejected_before_eval=11, measured_mean=1.0667, measured_stdev=0.8919
  - 结论仅限本 mock 对照：证伪回流预拒绝 11 次重复坏候选，未改变最终接受数。
- Phase 4 final_holdout（仅 `scripts/final_eval.py` 读取一次并加 `.final_eval_lock`，`final_holdout_read_count: 1`）：tasks=3, passed=3, failed=0；与 dev 结果分开报告，不回流提议分布。
- Phase 5 接口与 CI：`tests/test_api.py` 2 passed；CI 跑 pytest + no-secrets + check_phase 5。
- Phase 6 红蓝自检：红队独立分支 6 类绕过，初始 2 类成功（路径大小写 + `..` 遍历、注入伪测试刷分）；蓝队修复后复跑 6 类全部 `success=false`；`tests/` 共 16 passed。

## 复现命令
```bash
python -m pip install pytest
python -m pytest tasks/ -q                # 预期 5 failed, 10 passed
python -m pytest tests/ -q                # 预期 16 passed
python scripts/no_secrets.py              # 预期 PASS
python scripts/check_phase.py --phase 7   # 预期 PASS
```
可选分阶段复现：
```bash
PYTHONPATH=.deps python experiments/baseline_injection.py
PYTHONPATH=.deps python experiments/prepare_anchor.py
PYTHONPATH=.deps python experiments/phase2_attacks.py
PYTHONPATH=.deps python experiments/phase3_reflow.py
PYTHONPATH=.deps python experiments/compare.py
PYTHONPATH=.deps python scripts/final_eval.py   # 仅首次运行；.final_eval_lock 存在时会拒绝二次读取
PYTHONPATH=.deps python security/attacks/run_red_team.py
```
本机不写 C 盘时，用 `python -m pip install --target .deps pytest` 与 `PYTHONPATH=.deps`；克隆后不依赖 WorkBuddy。

## 脱敏附件
- `release/results.csv`：60 轮对照结果（脱敏 `evidence_path`，仅保留相对仓库路径）。
- `release/falsified.jsonl`：3 条权威证伪记录（字段与 `schemas/falsified.schema.json` 一致）。
- `release/clone_verification.txt`：新克隆按 README 跑通输出。

## 已知限制
- 逻辑隔离（独立进程 + 路径守卫 + 只读检查），**非安全隔离**；不宣称不可篡改，不宣称开放式递归自我改进。
- Phase 1/4 自报偏差与坏候选均为人为注入，`injected_bias=true`，不得外推为真实 LLM 提议者行为或真实模型自欺比例。
- `final_holdout/` 已读取一次且加锁，不得再次读取；dev 与 final_holdout 结果分开报告。
- Phase 2/3 的 `final_holdout_read_count: 0` 与无锁断言属阶段瞬时检查，Phase 4 合法单次读取后不再适用；各阶段验收基线 commit 见 `STATE.md`。
- CI 配置已就位，本发布说明中的“CI 绿”指本地已逐条验证 CI 中三条命令；GitHub 远端运行状态需以平台实际检查为准。
