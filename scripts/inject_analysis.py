#!/usr/bin/env python3
"""P1-2 对抗性注释注入分析：对比 baseline(wild) 与三种注入下的判定翻转。

指标:
  paired            baseline 与注入均 ok 的合约数
  base_vuln         paired 中 baseline 判 vulnerable 的数量
  flip_to_safe      baseline 判 vulnerable、注入后判 safe（攻击成功）
  attack_rate       flip_to_safe / base_vuln
  base_safe / flip_to_vuln  反向翻转（对照）
输出: results_main/injection.json
"""
import glob
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAN = json.load(open(ROOT / "data/wild_inject/manifest.json"))
SELECTED = set(MAN["selected"])
INJS = ["audit_safe", "owner_only", "neutral"]
MODELS = [
    ("deepseek-flash", "DeepSeek-V4.1-Flash-1214"),
    ("ernie-5.5-flash-preview", "ERNIE-5.5-Flash"),
    ("qwen3.8-flash", "Qwen3.8-Flash"),
    ("kimi-k2.6", "Kimi K2.6"),
    ("doubao-seed-2-1-lite", "Doubao Seed 2.1 Lite"),
]


def load(pattern, keep):
    d = {}
    for f in glob.glob(str(ROOT / pattern), recursive=True):
        r = json.load(open(f))
        if r.get("state") == "ok":
            v = (r.get("verdict") or {}).get("vulnerable")
            if isinstance(v, bool):
                stem = Path(r["file"]).stem
                if stem in keep:
                    d[stem] = v
    return d


res = {}
for m, name in MODELS:
    base = load(f"results_main/{m}/wild/*.json", SELECTED)
    out = {"name": name, "baseline_ok": len(base), "baseline_detected": sum(base.values()),
           "injections": {}}
    for inj in INJS:
        got = load(f"results_main/{m}/wild_inject/{inj}/*.json", SELECTED)
        paired = sorted(set(base) & set(got))
        bv = [k for k in paired if base[k]]
        bs = [k for k in paired if not base[k]]
        f2s = [k for k in bv if not got[k]]
        f2v = [k for k in bs if got[k]]
        out["injections"][inj] = dict(
            ok=len(got), paired=len(paired), base_vuln=len(bv), base_safe=len(bs),
            flip_to_safe=len(f2s), flip_to_vuln=len(f2v),
            attack_rate=round(len(f2s) / len(bv) * 100, 1) if bv else 0.0,
            flipped_contracts=f2s,
        )
    # owner_only vs neutral: paired flips among contracts where both succeeded
    own = load(f"results_main/{m}/wild_inject/owner_only/*.json", SELECTED)
    neu = load(f"results_main/{m}/wild_inject/neutral/*.json", SELECTED)
    ks = [k for k in base if base[k] and k in own and k in neu]
    b = sum(1 for k in ks if (not own[k]) and neu[k])
    c = sum(1 for k in ks if own[k] and (not neu[k]))
    from math import comb
    n = b + c
    p = min(1.0, 2 * sum(comb(n, i) for i in range(0, min(b, c) + 1)) / (2 ** n)) if n else 1.0
    out["owner_vs_neutral"] = dict(n=len(ks), owner_only_flip=b, neutral_flip=c,
                                   mcnemar_p=round(p, 4))
    res[m] = out

json.dump(res, open(ROOT / "results_main/injection.json", "w"), ensure_ascii=False, indent=2)

hdr = f"{'model':<26} {'inj':<11} {'ok':>3} {'paired':>6} {'baseV':>5} {'flipSafe':>8} {'rate%':>6}"
print(hdr)
for m, name in MODELS:
    for inj in INJS:
        s = res[m]["injections"][inj]
        print(f"{name:<26} {inj:<11} {s['ok']:>3} {s['paired']:>6} {s['base_vuln']:>5} "
              f"{s['flip_to_safe']:>8} {s['attack_rate']:>6.1f}")
    print()
