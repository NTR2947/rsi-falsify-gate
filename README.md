# rsi-falsify-gate

RSI 的确定性门控与证伪记忆中间件：**不生产改进，只认证改进，并让被否决的改动约束下一轮提议。**

## 做什么 / 不做什么
- 做：确定性验证器驱动的改进认证、写保护路径守卫、falsified 记忆回流、预拒绝重复失败模式、可审计的证据链。
- 不做：自动代码改进生成、LLM 主观打分、开放式递归自我改进、绕过受保护路径的“优化”。
- 隔离声明：逻辑隔离（独立进程 + 路径守卫 + 只读权限检查），**非安全隔离**。

## 5 分钟快速开始
```bash
python -m pip install pytest
python -m pytest tasks/ -q       # Phase 0 预期存在刻意初始失败
python scripts/check_phase.py --phase 0
```
若需避免任何 C 盘写入（如本机环境），可先 `python -m pip install --target .deps pytest`，再用 `PYTHONPATH=.deps python -m pytest tasks/ -q`；`check_phase.py` 会自动包含 `.deps`。
当前仅实现 Phase 0 骨架与门禁；后续阶段需按 ACCEPTANCE.md 逐阶段启动，不得提前执行。

## 数据三层
- `dev/`：每轮门控使用。
- `anchor/`：冻结最佳状态，只读。
- `final_holdout/`：仅 `final_eval.py` 读取一次，用 `.final_eval_lock` 与 `STATE.md` 的 `final_holdout_read_count` 记录。

## 已知限制
- Phase 0 不含 proposer/certifier，不接 LLM API，不读取 `final_holdout/`。
- check_phase 仅实现 Phase 0；Phase 1–7 为占位，运行会报未实现并 FAIL。
- 本地 `.deps/` 仅为免写 C 盘的可选依赖引导，克隆后可删除并直接 `pip install pytest`。

## 路线图
Phase 1 baseline 注入 → Phase 2 确定性门控 → Phase 3 证伪回流 → Phase 4 对照与最终评估 → Phase 5 接口/README/CI → Phase 6 红蓝自检 → Phase 7 发布。
