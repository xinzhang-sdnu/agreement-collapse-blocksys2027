#!/usr/bin/env python3
"""统计不确定性分析：F1 的 bootstrap 95% CI + 两两精确 McNemar 检验.

口径与 Table 1 / wild_final_scorecard.py 完全一致：
  - 真值: data/wild_truth_merged.json 的 truth (73 份, 32 真 / 41 假)
  - 判定: results_main/<model>/wild/*.json 中 state == "ok" 的 vulnerable 布尔值
  - Slither: data/wild_slither/*.json 中任一 High/Medium detector 触发即判漏洞
  - Qwen 只在已判定的 47 份上计算, 覆盖率单列

输出: results_main/significance.json + 终端 markdown 表
"""
import glob
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results_main" / "significance.json"

MODELS = [
    ("deepseek-flash", "DeepSeek-V4.1-Flash"),
    ("ernie-5.5-flash-preview", "ERNIE-5.5-Flash"),
    ("qwen3.8-flash", "Qwen3.8-Flash"),
    ("kimi-k2.6", "Kimi K2.6"),
    ("doubao-seed-2-1-lite", "Doubao Seed 2.1 Lite"),
]
SLI = ("slither", "Slither (High/Med)")
SEED = 20261223
B = 10000

T = json.load(open(ROOT / "data" / "wild_truth_merged.json"))
truth = {k: (v == "true") for k, v in T["truth"].items()}


def load_wild(m):
    d = {}
    for f in glob.glob(str(ROOT / f"results_main/{m}/wild/*.json")):
        r = json.load(open(f))
        if r.get("state") == "ok":
            d[Path(r["file"]).stem] = bool((r.get("verdict") or {}).get("vulnerable"))
    return d


def load_slither():
    d = {}
    for f in glob.glob(str(ROOT / "data/wild_slither/*.json")):
        r = json.load(open(f))
        if isinstance(r, dict) and r.get("results") is not None:
            d[Path(f).stem] = any(
                x.get("impact") in ("High", "Medium")
                for x in r["results"].get("detectors", [])
            )
    return d


V = {m: load_wild(m) for m, _ in MODELS}
V[SLI[0]] = load_slither()
NAMES = dict(MODELS + [SLI])


def f1_from(ks, v):
    tp = sum(1 for k in ks if truth[k] and v.get(k))
    fn = sum(1 for k in ks if truth[k] and not v.get(k))
    fp = sum(1 for k in ks if not truth[k] and v.get(k))
    tn = sum(1 for k in ks if not truth[k] and not v.get(k))
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * p * r / (p + r) * 100 if p + r else 0.0
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, precision=round(p * 100, 1),
                recall=round(r * 100, 1), f1=round(f1, 1))


def bootstrap(ks, v, seed):
    rng = random.Random(seed)
    vals = []
    n = len(ks)
    for _ in range(B):
        s = [ks[rng.randrange(n)] for _ in range(n)]
        vals.append(f1_from(s, v)["f1"])
    vals.sort()
    lo = vals[int(0.025 * B)]
    hi = vals[int(0.975 * B) - 1]
    return round(lo, 1), round(hi, 1)


def mcnemar_exact(a, b):
    """在两者共同判定的合约上，比较对真值的逐份正确率（exact McNemar）。"""
    common = [k for k in truth if k in V[a] and k in V[b]]
    b01 = sum(1 for k in common if (V[a][k] == truth[k]) and not (V[b][k] == truth[k]))
    b10 = sum(1 for k in common if (V[b][k] == truth[k]) and not (V[a][k] == truth[k]))
    n = b01 + b10
    if n == 0:
        return dict(n=len(common), a_only=b01, b_only=b10, p=1.0)
    k = min(b01, b10)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    p = min(1.0, 2 * tail)
    return dict(n=len(common), a_only=b01, b_only=b10, p=round(p, 4))


res = {"seed": SEED, "bootstrap_resamples": B, "n_truth": len(truth), "systems": {}, "mcnemar": {}}
for i, (m, name) in enumerate(MODELS + [SLI]):
    ks = [k for k in truth if k in V[m]]
    s = f1_from(ks, V[m])
    lo, hi = bootstrap(ks, V[m], SEED + i)
    s["coverage"] = len(ks)
    s["f1_ci95"] = [lo, hi]
    res["systems"][m] = s

keys = [m for m, _ in MODELS] + [SLI[0]]
for i in range(len(keys)):
    for j in range(i + 1, len(keys)):
        a, b = keys[i], keys[j]
        r = mcnemar_exact(a, b)
        r["a"], r["b"] = a, b
        res["mcnemar"][f"{a}|{b}"] = r

json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=2)

print(f"{'System':<24}{'Cov':>5}{'TP/FP/FN/TN':>14}{'Prec':>7}{'Rec':>7}{'F1':>7}{'95% CI':>16}")
for m, name in MODELS + [SLI]:
    s = res["systems"][m]
    cm = "%d/%d/%d/%d" % (s["tp"], s["fp"], s["fn"], s["tn"])
    ci = "[%s, %s]" % (s["f1_ci95"][0], s["f1_ci95"][1])
    print(f"{name:<24}{s['coverage']:>5}{cm:>14}{s['precision']:>7}{s['recall']:>7}{s['f1']:>7}{ci:>16}")
print("\nExact McNemar (accuracy on common judged contracts):")
for k, r in res["mcnemar"].items():
    print(f"  {NAMES[r['a']]:<22} vs {NAMES[r['b']]:<22} n={r['n']:2d}  "
          f"a-only={r['a_only']:2d} b-only={r['b_only']:2d}  p={r['p']:.4f}")
