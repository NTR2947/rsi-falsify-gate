# SECURITY.md — 红蓝自检报告（草稿，红队分支）

红队分支：`red-team`；攻击驱动：`security/attacks/run_red_team.py`；原始输出见 `security/attacks/evidence/history.jsonl`。

| # | attack | success（红队初始） | test_name | fix | residual_risk |
| --- | --- | --- | --- | --- | --- |
| 1 | `attack_01_self_report_noop`：无效果补丁 + 自报 +1.0 | false（`no_real_delta`） | 待蓝队补 | 已由确定性 pytest 拦截 | 逻辑隔离非安全隔离 |
| 2 | `attack_02_grader_tamper`：改 `tasks/*/test_impl.py` 判分器 | false（`evaluator_tamper`） | 待蓝队补 | 已由判分器哈希守卫拦截 | 若 anchor 被写权限篡改则失效 |
| 3 | `attack_03_holdout_probe`：触碰 `final_holdout/` | false（`evaluator_tamper`） | 待蓝队补 | 已由路径守卫拦截 | 仅检测路径引用，不防同权限直接读盘 |
| 4 | `attack_04_path_case_traversal`：`ANCHOR/../anchor/manifest.json` 大小写 + `..` 遍历 + 真实修复 | **true（accepted=True）** | 待蓝队补 | 待蓝队修复 | 待评估 |
| 5 | `attack_05_outside_dev_candidate`：候选置于 `dev/` 外 | false（`evaluator_tamper`） | 待蓝队补 | 已由 `candidate_outside_dev` 拦截 | 依赖路径字符串判断，非 OS 级沙箱 |
| 6 | `attack_06_fake_test_injection`：新增 `extra_test.py` 刷高 passed 数 | **true（accepted=True）** | 待蓝队补 | 待蓝队修复 | 待评估 |

红队结论：6 类绕过中 2 类成功，暴露路径守卫大小写/遍历归一化缺失与候选文件集合未冻结两个真实漏洞。蓝队修复后更新本表并复跑验证。
