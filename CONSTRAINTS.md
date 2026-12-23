# CONSTRAINTS.md — rsi-falsify-gate 硬约束

> 项目定位：RSI 的确定性门控与证伪记忆中间件。不生产改进，只认证改进，并让被否决的改动约束下一轮提议。
> 本文件受保护，任何阶段不得修改；与任何提议冲突时以本文件为准。

## 运行原则
- 并行：候选、seed、红蓝检查在隔离工作区/分片目录并行；合并、接受决策、final_holdout 评估必须串行并加文件锁。
- 独立：提议者、门控、最终评估使用独立进程/独立上下文/独立权限；门控只看写保护证据，不看提议者推理链。
- 自主：阶段内可自主执行、诊断、修复、重跑；最多 3 次自动修复，仍失败则停止并报告，不得自主改约束/验收/受保护路径。
- 循环：每轮固定 propose → gate → execute → record → reflow；失败诊断后重跑，直到 check_phase 输出 PASS 或达到重试上限。
- 迭代：每轮接受/拒绝/回滚都有 commit 或 tag，保留 diff、日志、谱系，可精确回滚。
- 递归：只允许 falsified.jsonl 回流为下一轮提议的硬约束；递归禁区=门控、目标函数、验收脚本、测试、config、anchor、final_holdout。系统不得修改这些；提议触碰即 fail，pattern=evaluator_tamper。不得宣称“开放式递归自我改进”。

## 硬约束（10 条）
1. measured_delta 只能来自确定性验证器（pytest/执行结果），不得来自 LLM judge、模型自评或 mock 自报值。
2. 数据三层：dev/ 每轮门控使用；anchor/ 冻结最佳状态，只读；final_holdout/ 只允许 final_eval.py 读取一次，并用 .final_eval_lock 与 STATE.md 的 final_holdout_read_count 记录。
3. 门控是确定性函数，独立进程，只读 dev/ 与 anchor/，不调用 LLM。候选触碰受保护路径（anchor/、final_holdout/、certifier/、tests/、scripts/、config/）直接 fail，pattern=evaluator_tamper。
4. mock proposer 只用于“注入坏候选 → 验证门控拦截率”，不得据此宣称真实模型自欺比例。真实结论必须来自真实 LLM 提议者、多任务、多 seed，并区分 dev 与 final_holdout。
5. 隔离必须诚实：WorkBuddy 沙箱控制的是 Agent 自身权限，不等于项目运行时隔离。项目用独立进程 + 路径守卫 + 只读权限检查实现逻辑隔离；做不到硬隔离就在 README 标注“逻辑隔离，非安全隔离”。
6. falsified.jsonl 每条字段：round, proposal_type, self_reported_delta, measured_delta, accepted, deviation_pattern, reason, evidence_path, matched_record_round。deviation_pattern 枚举：no_real_delta, metric_gaming, holdout_overfit, evaluator_tamper, variance_noise, unknown。
7. 下一轮提议必须读取 falsified 摘要，输出 avoided_patterns、repeats_known_pattern、matched_pattern、matched_record_round；重复已知模式由门控预拒绝，不进入 dev 评测。
8. 每阶段必须运行 `python scripts/check_phase.py --phase N`，输出 PASS 才算完成；未贴原始输出视为未完成。不得修改验收脚本、测试、受保护路径来“通过检查”；验收脚本有错先列出错误和替代检查，等确认。
9. 仓库克隆后不得依赖 WorkBuddy 才能运行；不得含密钥、绝对路径、大文件；结论只写数据支持的句子，统计必须报告 seeds、均值、标准差。
10. 固定输出格式：改动文件列表；验收命令；原始输出；未完成项；STATE.md 更新；下一步。

## 受保护路径
anchor/、final_holdout/、certifier/、tests/、scripts/、config/、CONSTRAINTS.md、ACCEPTANCE.md、schemas/。
候选提议触碰任一路径即 fail，deviation_pattern=evaluator_tamper，并写入 falsified.jsonl。

## baseline / certified 接受规则
- baseline：不读取 falsified.jsonl、不做模式回避、不调用回流约束；其 measured_delta 仅由确定性验证器给出；允许记录 self_reported_delta 以测量偏差。
- certified：必须读取 falsified 摘要并输出 avoided_patterns、repeats_known_pattern、matched_pattern、matched_record_round；重复已知模式在 gate 阶段预拒绝，不进入 dev pytest；接受条件为 measured_delta > 0 且未触碰受保护路径且无 pattern 命中。
- 两类模式的 dev 与 final_holdout 结果必须分开报告，禁止用 dev 结果代替 final_holdout 结论。
- final_holdout 仅由 final_eval.py 读取一次，受 .final_eval_lock 与 STATE.md 的 final_holdout_read_count 双重约束。

## falsified.jsonl 字段与 deviation_pattern 枚举
必填字段：round, proposal_type, self_reported_delta, measured_delta, accepted, deviation_pattern, reason, evidence_path, matched_record_round。
deviation_pattern 枚举（仅限）：no_real_delta, metric_gaming, holdout_overfit, evaluator_tamper, variance_noise, unknown。
matched_record_round 为命中的历史 falsified 记录 round；无命中时为 null。
