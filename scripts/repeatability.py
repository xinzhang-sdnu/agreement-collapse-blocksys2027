#!/usr/bin/env python3
"""可重复性检验：同一 prompt / temperature 0 下三次独立调用的判定稳定性。

数据: results_main/<model>/wild (原始一次) + wild_rep2 + wild_rep3 (各 73 份真值)
指标: 三次全同比例、两两一致率、至少翻转一次的份数、三次多数投票后的 F1
输出: results_main/repeatability.json
"""
import glob
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T = json.load(open(ROOT / "data/wild_truth_merged.json"))
truth = {k: (v == "true") for k, v in T["truth"].items()}

MODELS = [
    ("deepseek-flash", "DeepSeek-V4.1-Flash"),
    ("ernie-5.5-flash-preview", "ERNIE-5.5-Flash"),
    ("kimi-k2.6", "Kimi K2.6"),
]


def load(d):
    out = {}
    for f in glob.glob(str(ROOT / d / "*.json")):
        r = json.load(open(f))
        if r.get("state") == "ok":
            out[Path(r["file"]).stem] = bool((r.get("verdict") or {}).get("vulnerable"))
    return out


def f1(ks, lab, v):
    tp = sum(1 for k in ks if lab[k] and v[k])
    fn = sum(1 for k in ks if lab[k] and not v[k])
    fp = sum(1 for k in ks if not lab[k] and v[k])
    p = tp / (tp + fp) * 100 if tp + fp else 0
    r = tp / (tp + fn) * 100 if tp + fn else 0
    return round(2 * p * r / (p + r), 1) if p + r else 0, round(p, 1), round(r, 1)


res = {}
for m, name in MODELS:
    runs = [load(f"results_main/{m}/wild"), load(f"results_main/{m}/wild_rep2"),
            load(f"results_main/{m}/wild_rep3")]
    ks = [k for k in truth if all(k in r for r in runs)]
    n = len(ks)
    allsame = [k for k in ks if runs[0][k] == runs[1][k] == runs[2][k]]
    flips = [k for k in ks if k not in allsame]
    pair = {}
    for i, j in ((0, 1), (0, 2), (1, 2)):
        pair[f"{i+1}-{j+1}"] = round(sum(runs[i][k] == runs[j][k] for k in ks) / n * 100, 1)
    maj = {k: (sum(runs[r][k] for r in range(3)) >= 2) for k in ks}
    base_f1 = f1(ks, truth, runs[0])
    maj_f1 = f1(ks, truth, maj)
    res[m] = dict(name=name, n=n, all_three_agree=len(allsame),
                  all_three_agree_pct=round(len(allsame) / n * 100, 1),
                  flipped=len(flips), flipped_contracts=flips,
                  pairwise=pair,
                  base_f1_prec_rec=base_f1, majority_f1_prec_rec=maj_f1,
                  flip_detail={k: [int(runs[r][k]) for r in range(3)] + [int(truth[k])] for k in flips})
    print(f"{name:<24} n={n} all-same {len(allsame)}/{n} ({len(allsame)/n*100:.1f}%)  "
          f"pairs {pair}  flipped {len(flips)}  F1 base {base_f1[0]} -> majority {maj_f1[0]}")
    for k in flips:
        print(f"    flip {k[:12]} runs={[int(runs[r][k]) for r in range(3)]} truth={int(truth[k])}")

json.dump(res, open(ROOT / "results_main" / "repeatability.json", "w"), ensure_ascii=False, indent=2)
