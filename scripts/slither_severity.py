#!/usr/bin/env python3
"""Slither severity sensitivity on the 73-contract truth set.

Thresholds: High only; High+Medium (paper baseline); High+Medium+Low;
all impacts (including Informational/Optimization).
Output: results_main/slither_severity.json
"""
import glob
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T = json.load(open(ROOT / "data/wild_truth_merged.json"))["truth"]
THRESH = [
    ("High", {"High"}),
    ("High+Medium", {"High", "Medium"}),
    ("High+Medium+Low", {"High", "Medium", "Low"}),
    ("All", {"High", "Medium", "Low", "Informational", "Optimization"}),
]


def load(impacts):
    d = {}
    for f in glob.glob(str(ROOT / "data/wild_slither/*.json")):
        r = json.load(open(f))
        if isinstance(r, dict) and r.get("results") is not None:
            d[Path(f).stem] = any(x.get("impact") in impacts
                                  for x in r["results"].get("detectors", []))
    return d


res = {}
for name, th in THRESH:
    V = load(th)
    ks = [a for a in T if a in V]
    tp = sum(1 for a in ks if T[a] == "true" and V[a])
    fn = sum(1 for a in ks if T[a] == "true" and not V[a])
    fp = sum(1 for a in ks if T[a] == "false" and V[a])
    tn = sum(1 for a in ks if T[a] == "false" and not V[a])
    p = tp / (tp + fp) * 100 if tp + fp else 0
    r = tp / (tp + fn) * 100 if tp + fn else 0
    f1 = 2 * p * r / (p + r) if p + r else 0
    res[name] = dict(n=len(ks), tp=tp, fp=fp, fn=fn, tn=tn,
                     precision=round(p, 1), recall=round(r, 1), f1=round(f1, 1))
    print(f"{name:<16} n={len(ks)} TP={tp:2d} FP={fp:2d} FN={fn:2d} TN={tn:2d} "
          f"P={p:5.1f} R={r:5.1f} F1={f1:5.1f}")

json.dump(res, open(ROOT / "results_main/slither_severity.json", "w"),
          ensure_ascii=False, indent=2)
