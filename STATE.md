# STATE.md — rsi-falsify-gate 状态

- 当前阶段：Phase 0（仓库骨架与门禁文件）— 已完成，待启动 Phase 1
- commit: d54d1dfae86190a4a193d56c8e67037662591201（Phase 0 验收 PASS 基线）
- final_holdout_read_count: 0

## 已完成
- [x] Phase 0 目录骨架、CONSTRAINTS.md、ACCEPTANCE.md、config、schemas、check_phase 框架
- [x] tasks/ 6 个修复任务（5 个初始失败）、final_holdout/ 3 个不重叠任务（本阶段未读取其内容）
- [x] 首次 commit 与 Phase 0 验收 PASS（5 failed, 10 passed；check_phase 0 PASS；git clean）

## 未完成
- Phase 1–7（按总控逐阶段启动，不得提前执行）

## 下一步命令
```
# 新会话先粘总控 + “当前 Phase 1。只执行本阶段。”
PYTHONPATH=.deps python -m pytest tasks/ -q
python scripts/check_phase.py --phase 1
git status --porcelain
```

## 已知风险
- 本机 pytest 以本地 `.deps/` 提供（不写 C 盘），验收命令使用 `PYTHONPATH=.deps`；克隆后按 README 执行 `pip install pytest` 即可，不依赖 WorkBuddy。
- 隔离为逻辑隔离（独立进程 + 路径守卫 + 只读检查），非安全隔离。
- Phase 0 的 tasks/ 含刻意初始失败用例，属预期设计，非缺陷。
