# W12 Mythril 第二静态分析基线（2026-12-23）

脚本: `scripts/mythril_baseline.py`
环境: `.venv-myth`（Python 3.9 + Mythril 0.24.8），solc 0.4.11–0.6.12 本地副本
设置: 73 份真值合约；`myth analyze --solv <pragma> -o json --execution-timeout 90 --solver-timeout 5000`，4 并行，单合约 subprocess 超时 320 s
输出: `results_main/mythril/<addr>.json`（state / solc / issues 摘要）与 `results_main/mythril_summary.json`

| 阈值 | n | TP | FP | FN | TN | P | R | F1 |
|---|---|---|---|---|---|---|---|---|
| High | 63 | 8 | 9 | 20 | 26 | 47.1 | 28.6 | 35.6 |
| High+Medium | 63 | 19 | 23 | 9 | 12 | 45.2 | 67.9 | 54.3 |
| High+Medium+Low | 63 | 21 | 27 | 7 | 8 | 43.8 | 75.0 | 55.3 |

覆盖: 63/73 返回（9 timeout，1 error；error 为编译/旧语法问题）。
结论: Mythril High/Medium F1 54.3，高于 Slither 的 49.4，但仍低于全部六个基线 LLM（最低 Doubao 60.2）；含 Low 为 55.3。第二静态基线不改变主结论。
论文: RQ2 的 severity sensitivity 句后补一句 "Mythril 0.24.8 (High/Medium, 63/73 completed) reaches F1 54.3; adding Low yields 55.3, still below every LLM."；为压回 14 页，删去 Related Work 末尾重复的 gap 句。
