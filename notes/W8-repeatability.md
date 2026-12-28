# W8 P0-2 可重复性重跑（2026-12-23）

设置: 73 份真值合约 × DeepSeek / ERNIE / Kimi × 额外 2 次（共 3 次），temperature 0，同 prompt p1-zh-json
数据: results_main/<model>/wild (第1次) + wild_rep2 + wild_rep3
脚本: scripts/repeatability.py → results_main/repeatability.json
花费: 438 次调用，¥23.61（DeepSeek ¥7.11 / ERNIE ¥13.08 / Kimi ¥3.42）；全项目累计 4,273 calls，¥162.7

| 模型 | 三次全同 | 两两一致 | 翻转份数 | 单次 F1 | 三次多数 F1 (P/R) |
|---|---|---|---|---|---|
| DeepSeek-V4.1-Flash | 57/73 78.1% | 83.6–87.7% | 16 | 80.0 | 77.3 (67.4/90.6) |
| ERNIE-5.5-Flash | 47/73 64.4% | 75.3–76.7% | 26 | 76.7 | 77.3 (67.4/90.6) |
| Kimi K2.6 | 70/73 95.9% | 95.9–98.6% | 3 | 62.1 | 61.0 (43.8/100.0) |

发现: 稳定性模型特异；Kimi 极稳定，DeepSeek/ERNIE 在 temperature 0 下也有 16/26 份翻转；三次多数后 DeepSeek 与 ERNIE 完全打平（77.3），排名不变。
论文: RQ2 新增 "Repeatability." 段；成本账同步为 4,273 calls / ¥162.7；删除与 Table 4 重复的 Fig 6 以回到 14 页。
