#!/usr/bin/env python3
"""W4 终版野外成绩单: 六模型 + Slither vs 终版真值 (73 份, 32真/41假)."""
import json, glob
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T = json.load(open(ROOT / 'data/wild_truth_merged.json'))
truth = T['truth']                       # stem -> 'true'/'false'
n_true = sum(1 for v in truth.values() if v == 'true')

rows = []
for d in sorted(glob.glob(str(ROOT / 'results_main/*/wild'))):
    mk = Path(d).parent.name
    tp = fp = fn = tn = 0
    judged = 0
    for stem, lab in truth.items():
        f = Path(d) / f'{stem}.json'
        if not f.exists():
            continue
        r = json.load(open(f))
        if r.get('state') != 'ok':
            continue
        v = (r.get('verdict') or {})
        flag = bool(v.get('vulnerable'))
        judged += 1
        if lab == 'true':
            tp += flag
            fn += (not flag)
        else:
            fp += flag
            tn += (not flag)
    prec = tp / (tp + fp) * 100 if tp + fp else 0
    rec = tp / (tp + fn) * 100 if tp + fn else 0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0
    rows.append((mk, judged, tp, fp, fn, tn, prec, rec, f1))

# Slither: H/M 告警视为"判漏洞"
tp = fp = fn = tn = 0
judged = 0
for stem, lab in truth.items():
    f = ROOT / 'data/wild_slither' / f'{stem}.json'
    if not f.exists():
        continue
    d = json.load(open(f))
    if not (isinstance(d, dict) and d.get('results') is not None):
        continue
    hm = any(x.get('impact') in ('High', 'Medium') for x in d['results'].get('detectors', []))
    judged += 1
    if lab == 'true':
        tp += hm
        fn += (not hm)
    else:
        fp += hm
        tn += (not hm)
prec = tp / (tp + fp) * 100 if tp + fp else 0
rec = tp / (tp + fn) * 100 if tp + fn else 0
f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0
rows.append(('slither(H/M)', judged, tp, fp, fn, tn, prec, rec, f1))

rows.sort(key=lambda r: -r[8])
print(f"真值: {len(truth)} 份 (真 {n_true} / 假 {len(truth)-n_true})")
print(f"{'模型':<24}{'判定':>5}{'TP':>4}{'FP':>4}{'FN':>4}{'TN':>4}{'查准%':>8}{'查全%':>8}{'F1':>7}")
for mk, j, tp, fp, fn, tn, p, r, f in rows:
    cov = f"({j}/{len(truth)})" if j < len(truth) else "(满)"
    print(f"{mk:<24}{cov:>6}{tp:>4}{fp:>4}{fn:>4}{tn:>4}{p:>8.1f}{r:>8.1f}{f:>7.1f}")
