# W7 P0-3 真值协议消融（2026-12-23，零 API 成本）

脚本: `scripts/protocol_ablation.py` → `results_main/protocol_ablation.json`
论文位置: Section 3.3 末段 "What each gate contributes." + Discussion Construct validity 交叉引用

## 1. Compile gate（22 不可编译 vs 77 可编译 flag rate）
| 系统 | 可编译 | 不可编译 |
|---|---|---|
| DeepSeek | 50/77 64.9% | 17/22 77.3% |
| ERNIE | 44/77 57.1% | 16/22 72.7% |
| Qwen | 45/50 90.0% | 10/10 100% |
| Kimi | 75/77 97.4% | 21/22 95.5% |
| Doubao | 75/77 97.4% | 21/22 95.5% |
| Slither | 52/77 67.5% | 无记录 |

结论: 不可编译样本无真值可建，且所有系统 flag 73–100%，保守/激进差距被抹平（DeepSeek 64.9→77.3, ERNIE 57.1→72.7）。

## 2. 规则裁决 vs 六系统多数投票
- 多数投票与裁决真值分歧 29/73（另有 7 份平票），29 份全部是把 clean 判成 vulnerable（无一是漏报）
- 以多数投票为标签: Qwen F1 92.5、Kimi 92.4、Doubao 90.9、DeepSeek 88.1、Slither 83.6、ERNIE 80.4（n=66 非平票）
- 结论: 共识标签会奖励"狼来了"阵营，裁决规则不可省

## 3. Criterion A 放宽（翻转清单逐条来自 wild-answers-ai.txt 理由）
B1（+11 clean→vuln）: 7,8,12,13,16 (locked-ETH/griefing); 19,21,57,82,94 (owner-gated); 78 (rule-trap)
B2（再 +5）: 25,43,47 (approve-race 条件式); 84 (CEI 模式不可利用); 97 (被父类掩护的次序缺陷)

| 口径 | 正例 | DeepSeek | ERNIE | Qwen | Kimi | Doubao | Slither |
|---|---|---|---|---|---|---|---|
| A | 32 | 80.0/100 | 76.7/87.5 | 69.7/100 | 62.1/100 | 60.2/96.9 | 49.4/62.5 |
| B1 | 43 | 79.1/83.7 | 73.8/72.1 | 74.0/90.0 | 75.4/100 | 73.7/97.7 | 60.9/65.1 |
| B2 | 48 | 79.2/79.2 | 74.2/68.8 | 80.5/91.2 | 80.7/100 | 79.0/97.9 | 61.9/62.5 |

（每格 F1/Recall）
结论: 排名是口径依赖的；严格口径下 DeepSeek/ERNIE 领先，B2 下 Kimi 第一。论文以"预注册的严格口径"陈述排名，并在 Discussion 明示。
