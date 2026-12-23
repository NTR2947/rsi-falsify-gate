# dev/ — 每轮门控工作区

门控只读本目录与 `anchor/`；候选隔离目录为 `dev/candidate/`（临时生成，不入版本库）。
`anchor/` 冻结最佳状态，只读；`final_holdout/` 仅由 `final_eval.py` 在 Phase 4 读取一次。
