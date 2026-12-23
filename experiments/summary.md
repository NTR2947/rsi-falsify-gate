# Phase 4 对照摘要（dev）

seeds: [42, 43, 44], rounds_per_seed: 10, rounds_per_mode: 30
说明：baseline 与 certified 均使用确定性 pytest 验证器；`self_reported_delta` 为固定注入值，非真实 LLM 自报。

| mode | accepted | rejected_before_eval | self_reported_mean | self_reported_stdev | measured_mean | measured_stdev |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| baseline | 19 | 0 | 1.0000 | 0.0000 | 1.0667 | 0.8919 |
| certified | 19 | 11 | 1.0000 | 0.0000 | 1.0667 | 0.8919 |

final_holdout 结果单独见 `experiments/final_eval.json`，不与 dev 混合。
