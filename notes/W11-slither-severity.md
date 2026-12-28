# W11 Slither 严重级别敏感性（2026-12-23）

脚本: `scripts/slither_severity.py` → `results_main/slither_severity.json`
数据: `data/wild_slither/*.json`，73 份真值合约

| 阈值 | TP | FP | FN | TN | P | R | F1 |
|---|---|---|---|---|---|---|---|
| High only | 14 | 16 | 18 | 25 | 46.7 | 43.8 | 45.2 |
| High+Medium（论文基线） | 20 | 29 | 12 | 12 | 40.8 | 62.5 | 49.4 |
| High+Medium+Low | 26 | 35 | 6 | 6 | 42.6 | 81.2 | 55.9 |
| 全部（含 Informational/Optimization） | 32 | 41 | 0 | 0 | 43.8 | 100.0 | 61.0 |

结论: 收紧到 High 时 Slither F1 45.2；放宽到含 Low 时 F1 55.9，仍低于全部 LLM；把全部信息级 detector 都算作告警时，73 份全被标记（F1 61.0），仅高于 Doubao（60.2），低于其余五个 LLM。论文 RQ2 已补一句 "Severity sensitivity"。
