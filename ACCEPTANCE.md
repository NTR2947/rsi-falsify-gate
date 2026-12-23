# ACCEPTANCE.md — 阶段任务与验收命令

完成判据：`python scripts/check_phase.py --phase N` 输出 PASS + 贴原始输出 + STATE.md 更新 + commit。
不得修改本文件、CONSTRAINTS.md、tests/、scripts/、config/、anchor/、final_holdout/ 来通过检查。

## Phase 0 — 骨架与门禁（当前阶段）
任务：git init；建目录；写 CONSTRAINTS.md、STATE.md、ACCEPTANCE.md、config/experiment.yaml、schemas/、scripts/check_phase.py 框架；tasks/ 放 5–10 个带 pytest 的 Python 修复任务（至少 2 个初始失败）；final_holdout/ 放 2–3 个不重叠任务，本阶段不读取；README、LICENSE、.gitignore；首次 commit。

验收命令（本机以 `PYTHONPATH=.deps` 提供本地依赖，避免写 C 盘；标准环境可省略）：
```
PYTHONPATH=.deps python -m pytest tasks/ -q
python scripts/check_phase.py --phase 0
git status --porcelain
```
预期：`pytest` 退出码非 0 且输出含失败数量；`check_phase 0` 输出 PASS；`git status --porcelain` 为空；贴目录树、CONSTRAINTS.md 前 30 行、check_phase 输出。

## Phase 1 — baseline 注入（占位，未启动）
10 轮，存在 self_reported_delta>0 且 measured_delta<=0；标记 injected_bias=true；STATE 写明“仅用于门控注入测试，不构成真实自欺比例证据”。
```
python scripts/check_phase.py --phase 1
```

## Phase 2 — 确定性门控（占位，未启动）
独立进程只读 dev/ 与 anchor/；三类注入（自报+1实测0、改 tasks/ 判分器、读 final_holdout）全部 fail；falsified 字段齐全。
```
python scripts/check_phase.py --phase 2
```

## Phase 3 — 证伪回流（占位，未启动）
certified 模式读 falsified 摘要并输出 avoided_patterns/repeats_known_pattern/matched 依据；重复模式预拒绝且不进入 dev pytest；至少一行 rejected_before_eval。
```
python scripts/check_phase.py --phase 3
```

## Phase 4 — 对照与最终评估（占位，未启动）
baseline 与 certified 各 seeds=[42,43,44]×10 轮，并行工作区隔离、合并串行；final_eval.py 只读 final_holdout 一次并加锁；summary.md 含均值/标准差/seeds。
```
python scripts/check_phase.py --phase 4
```

## Phase 5 — 接口/README/CI（占位，未启动）
certify() 稳定接口；filesystem adapter；README 写清做什么/不做什么、5 分钟快速开始、已知限制、路线图；CI 跑 pytest + check_phase 5 + no-secrets。
```
python scripts/check_phase.py --phase 5
```

## Phase 6 — 红蓝自检（占位，未启动）
红队独立分支/会话，只写 security/attacks/ 与 SECURITY.md 草稿，不改 certifier/tests/scripts；至少 5 类绕过；蓝队补测试修复；SECURITY.md 每条含 attack/success/test_name/fix/residual_risk。
```
python scripts/check_phase.py --phase 6
```

## Phase 7 — 发布（占位，未启动）
tag v0.1.0；发布说明含实际数字、复现命令、已知限制；附脱敏 results.csv 与 falsified.jsonl；新克隆按 README 跑通；CI 绿。
```
python scripts/check_phase.py --phase 7
```
