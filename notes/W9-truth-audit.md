# W9 P1-1 真值质量审计（2026-12-23）

脚本: `scripts/truth_audit.py` → `results_main/truth_audit.json`
复核表: `notes/W9-ai-label-review.md`（31 条，待作者逐条确认）

## 1. 双人标注一致性
- B 区 37 份：一致 35/37 = 94.6%，Cohen's kappa = 0.877（95% bootstrap CI [0.68, 1.00]）
- 2×2：真真 11 / 假假 24 / 用户真-AI假 2 / 用户假-AI真 0
- 含 A 区 1 份共 38 份：kappa = 0.883

## 2. B-zone-only 指标（38 份，12 漏洞 / 26 净）
| 系统 | n | TP | FP | FN | P | R | F1 |
|---|---|---|---|---|---|---|---|
| DeepSeek-V4.1-Flash-1214 | 38 | 12 | 2 | 0 | 85.7 | 100 | 92.3 |
| ERNIE-5.5-Flash | 38 | 10 | 4 | 2 | 71.4 | 83.3 | 76.9 |
| Qwen3.8-Flash | 26 | 9 | 14 | 0 | 39.1 | 100 | 56.2 |
| Kimi K2.6 | 38 | 12 | 25 | 0 | 32.4 | 100 | 49.0 |
| Doubao Seed 2.1 Lite | 38 | 12 | 25 | 0 | 32.4 | 100 | 49.0 |
| Slither (High/Med) | 38 | 0 | 15 | 12 | 0.0 | 0.0 | 0.0 |

关键: Slither 的 20 个 TP 全部来自 A 区（20/20），B 区 12 个真漏洞一个没抓到 → 62.5% 的召回完全由共识区贡献。
DeepSeek 在 B 区 12/12、仅 2 FP，排名在去共识样本上更尖锐。

## 3. 待办
- 作者复核 31 条 AI 采纳标签（notes/W9-ai-label-review.md）
- 披露 AI 协标者模型身份，并检查是否与被评六模型同源

## 4. 作者复核结果（2026-12-23）
- 31 条 AI 采纳标签：作者全部确认（"31条全确认"），无改判。
- 论文 Section 3.3 已写入 "re-audited by the author"。
- AI 协标者模型身份: Gemini（Google），不在被评六模型之内；论文 3.3 与 Internal validity 已披露。
