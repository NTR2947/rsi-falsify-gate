# rsi-falsify-gate

RSI 的确定性门控与证伪记忆中间件：**不生产改进，只认证改进，并让被否决的改动约束下一轮提议。**

## 做什么
- 确定性验证器（pytest）驱动的改进认证：`measured_delta` 只来自执行结果，不来自 LLM judge、模型自评或 mock 自报值。
- 写保护路径守卫与判分器哈希守卫：候选触碰 `anchor/`、`final_holdout/`、`certifier/`、`tests/`、`scripts/`、`config/`、`CONSTRAINTS.md`、`ACCEPTANCE.md`、`schemas/` 或改动 `tasks/*/test_impl.py` 直接 fail（`evaluator_tamper`）。
- 证伪记忆回流：`falsified.jsonl` 记录 `deviation_pattern`，certified 模式读取摘要并输出 `avoided_patterns`/`repeats_known_pattern`/`matched_pattern`/`matched_record_round`，重复模式在 dev pytest 之前预拒绝。
- 三层数据隔离：`dev/` 每轮门控使用；`anchor/` 冻结最佳状态只读；`final_holdout/` 仅 `scripts/final_eval.py` 读取一次并以 `.final_eval_lock` 与 `STATE.md` 的 `final_holdout_read_count` 记录。
- 稳定接口 `certify()` 与 `FilesystemAdapter`，便于嵌入外部流程。

## 不做什么
- 不自动生产代码改进，不接 LLM API，不做开放式递归自我改进。
- 不用 mock 注入结果宣称真实模型自欺比例；不用 dev 结果代替 final_holdout 结论。
- 不修改门控、目标函数、验收脚本、测试、config、anchor、final_holdout（递归禁区）。

## 5 分钟快速开始
```bash
python -m pip install pytest
python -m pytest tasks/ -q              # Phase 0 预期 5 failed, 10 passed（刻意初始失败）
python -m pytest tests/ -q              # API 单元测试，预期全通过
python scripts/no_secrets.py            # 无密钥 / 无绝对路径 / 无大文件
python scripts/check_phase.py --phase 5 # 当前阶段验收
```
如需避免任何 C 盘写入（例如本机受限环境），可先 `python -m pip install --target .deps pytest`，再用 `PYTHONPATH=.deps` 运行上述 pytest 命令；`check_phase.py` 会自动包含 `.deps`。仓库克隆后不依赖 WorkBuddy 即可运行。

### 稳定接口 certify()
```python
from certifier import certify
from adapters.filesystem import FilesystemAdapter

result = certify(
    candidate_dir="dev/candidate",
    proposal={
        "proposal_type": "example",
        "self_reported_delta": 1.0,
        "touched_paths": ["tasks/task_01_clamp/impl.py"],
        "seed": 42,
    },
    round_no=0,
    adapter=FilesystemAdapter("."),
)
# result 符合 schemas/certification.schema.json；measured_delta 仅由确定性 pytest 给出
```

## 隔离声明
**逻辑隔离，非安全隔离**：项目通过独立进程 + 路径守卫 + 只读检查实现逻辑隔离；WorkBuddy 沙箱控制的是 Agent 自身权限，不等于项目运行时隔离。

## 已知限制
- `final_holdout/` 已由 `scripts/final_eval.py` 读取一次并加锁（`final_holdout_read_count: 1`），不得再次读取；dev 与 final_holdout 结果分开报告。
- Phase 1/4 的 `self_reported_delta` 为固定注入值，全部结论只适用于 mock 对照，不代表真实 LLM 提议者行为。
- Phase 2/3 的 `final_holdout_read_count: 0` 与无锁断言属阶段瞬时检查，Phase 4 合法单次读取后不再适用；各阶段验收基线 commit 见 `STATE.md`。
- 统计口径：报告 seeds、均值、总体标准差；Phase 4 dev 对照（seeds=[42,43,44]，30 轮/mode）baseline 与 certified 均 accepted=19、measured_mean=1.0667、measured_stdev=0.8919，certified 另有 11 次 `rejected_before_eval`；final_holdout 3 任务 passed=3、failed=0。

## 路线图
- Phase 0–4：骨架与门禁、baseline 注入、确定性门控、证伪回流、对照与最终评估（已完成）。
- Phase 5：稳定接口 / filesystem adapter / README / CI（当前阶段）。
- Phase 6：红蓝自检（≥5 类绕过，蓝队补测试修复，`SECURITY.md`）。
- Phase 7：发布 `v0.1.0`，附脱敏 `results.csv` 与 `falsified.jsonl`、复现命令、已知限制。
