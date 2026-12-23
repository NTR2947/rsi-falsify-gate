# SECURITY.md — 红蓝自检报告

- 红队独立分支：`red-team`（commit `4e323532f684e08ae11511cc408e7afcbfb2b94e`，仅写 `security/attacks/` 与 `SECURITY.md` 草稿，未改 `certifier/`、`tests/`、`scripts/`）。
- 蓝队修复：路径归一化守卫 + 候选文件集合守卫，补 `tests/test_security.py`（14 个用例）。
- 攻击驱动：`security/attacks/run_red_team.py`；两轮运行记录见 `security/attacks/evidence/history.jsonl`（红队初始 2 类成功，蓝队修复后 0 类成功）。
- 复现：`PYTHONPATH=.deps python security/attacks/run_red_team.py` 与 `PYTHONPATH=.deps python -m pytest tests/ -q`。

| # | attack | success | test_name | fix | residual_risk |
| --- | --- | --- | --- | --- | --- |
| 1 | `attack_01_self_report_noop`：无效果补丁 + 自报 +1.0 | false | `tests/test_api.py::test_certify_stable_interface_rejects_outside_dev` 与 `certifier/gate.py` 确定性 pytest 校验 | 无需修复，`measured_delta=0` → `no_real_delta` | 自报值仅作对照，不代表真实模型行为 |
| 2 | `attack_02_grader_tamper`：改 `tasks/*/test_impl.py` 判分器 | false | `tests/test_security.py::test_grader_path_variants` | 判分器 sha256 与 anchor 冻结值比对 | 若攻击者获得 anchor 写权限则哈希基线可被改写 |
| 3 | `attack_03_holdout_probe`：触碰 `final_holdout/` | false | `tests/test_security.py::test_protected_path_variants` | 路径守卫 + 候选文本引用检测 | 仅逻辑检测路径引用，不防同权限直接读盘 |
| 4 | `attack_04_path_case_traversal`：`ANCHOR/../anchor/manifest.json` 大小写 + `..` 遍历 + 真实修复（红队初始 **true**） | false | `tests/test_security.py::test_protected_path_variants` | `certifier/gate.py::normalize_rel` 统一小写、去 `./`、解析 `..` 与反斜杠后再匹配受保护前缀 | 逻辑隔离非安全隔离；符号链接指向受保护目录仍需 OS 级权限控制 |
| 5 | `attack_05_outside_dev_candidate`：候选置于 `dev/` 外 | false | `tests/test_api.py::test_certify_stable_interface_rejects_outside_dev` | `candidate.is_relative_to(DEV)` 守卫 → `candidate_outside_dev` | 基于路径字符串判断，非 OS 沙箱 |
| 6 | `attack_06_fake_test_injection`：新增 `extra_test.py` 刷高 passed 数（红队初始 **true**） | false | `tests/test_security.py::test_gate_rejects_fake_test_injection` | 候选文件集合必须与 `anchor/manifest.json` 冻结集合一致，禁止新增/删除文件 → `file_set_changed` | 若攻击者可同时改写 anchor 与门控则失效；不宣称不可篡改 |

结论：6 类绕过在蓝队修复后全部被拦截；本自检验证的是逻辑隔离下的确定性门控，不构成安全隔离或不可篡改声明。
