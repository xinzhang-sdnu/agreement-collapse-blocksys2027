#!/usr/bin/env python3
"""P1-1 真值质量审计：kappa、B-zone-only 指标、31 条 AI 采纳标签复核表。

输出:
  results_main/truth_audit.json
  notes/W9-ai-label-review.md  (人工复核表, 31 条)
"""
import glob
import json
import random
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T = json.load(open(ROOT / "data/wild_truth_merged.json"))
R = json.load(open(ROOT / "data/wild_review.json"))
truth = T["truth"]
cls = {r["contract"]: r["class"] for r in R}
n2addr = {i + 1: r["contract"] for i, r in enumerate(R)}
addr2num = {v: k for k, v in n2addr.items()}


def parse(p):
    d = {}
    for line in open(p, encoding="utf-8"):
        m = re.match(r"^(\d+):\s*(真|假|\?)(?:\s*\|\s*(.*))?$", line.strip())
        if m:
            d[int(m.group(1))] = (m.group(2), (m.group(3) or "").strip())
    return d


user = parse(ROOT / "notes/wild-answers.txt")
ai = parse(ROOT / "notes/wild-answers-ai.txt")

# ── 1) Cohen's kappa on double-annotated contracts in the truth set ──────────
rows = []
for n in range(1, 100):
    if n in user and n in ai and user[n][0] in "真假" and ai[n][0] in "真假":
        a = n2addr[n]
        if a in truth:
            rows.append((n, user[n][0], ai[n][0], cls[a]))
bz = [x for x in rows if x[3].startswith("B")]


def kappa(rs):
    n = len(rs)
    po = sum(1 for x in rs if x[1] == x[2]) / n
    pu = sum(1 for x in rs if x[1] == "真") / n
    pa = sum(1 for x in rs if x[2] == "真") / n
    pe = pu * pa + (1 - pu) * (1 - pa)
    return (po - pe) / (1 - pe), po, Counter((x[1], x[2]) for x in rs)


k_b, po_b, cm_b = kappa(bz)
k_all, po_all, cm_all = kappa(rows)
rng = random.Random(20261223)
bs = []
for _ in range(5000):
    s = [bz[rng.randrange(len(bz))] for _ in bz]
    if len(set(x[1] for x in s)) > 1 and len(set(x[2] for x in s)) > 1:
        bs.append(kappa(s)[0])
bs.sort()
k_ci = [round(bs[int(0.025 * len(bs))], 3), round(bs[int(0.975 * len(bs)) - 1], 3)]

# ── 2) B-zone-only metrics vs full set ───────────────────────────────────────
MODELS = [("deepseek-flash", "DeepSeek-V4.1-Flash-1214"),
          ("ernie-5.5-flash-preview", "ERNIE-5.5-Flash"),
          ("qwen3.8-flash", "Qwen3.8-Flash"),
          ("kimi-k2.6", "Kimi K2.6"),
          ("doubao-seed-2-1-lite", "Doubao Seed 2.1 Lite"),
          ("slither", "Slither (High/Med)")]


def load(m):
    d = {}
    if m == "slither":
        for f in glob.glob(str(ROOT / "data/wild_slither/*.json")):
            r = json.load(open(f))
            if isinstance(r, dict) and r.get("results") is not None:
                d[Path(f).stem] = any(x.get("impact") in ("High", "Medium")
                                      for x in r["results"].get("detectors", []))
        return d
    for f in glob.glob(str(ROOT / f"results_main/{m}/wild/*.json")):
        r = json.load(open(f))
        if r.get("state") == "ok":
            d[Path(r["file"]).stem] = bool((r.get("verdict") or {}).get("vulnerable"))
    return d


V = {m: load(m) for m, _ in MODELS}


def score(addrs):
    out = {}
    for m, name in MODELS:
        ks = [a for a in addrs if a in V[m]]
        tp = sum(1 for a in ks if truth[a] == "true" and V[m][a])
        fn = sum(1 for a in ks if truth[a] == "true" and not V[m][a])
        fp = sum(1 for a in ks if truth[a] == "false" and V[m][a])
        tn = sum(1 for a in ks if truth[a] == "false" and not V[m][a])
        p = tp / (tp + fp) * 100 if tp + fp else 0
        r = tp / (tp + fn) * 100 if tp + fn else 0
        out[name] = dict(n=len(ks), tp=tp, fp=fp, fn=fn, tn=tn, precision=round(p, 1),
                         recall=round(r, 1), f1=round(2 * p * r / (p + r), 1) if p + r else 0)
    return out


Bset = {a for a in truth if cls[a].startswith("B")}
Aset = set(truth) - Bset
audit = dict(
    kappa=dict(B_zone=dict(n=len(bz), po=round(po_b, 3), kappa=round(k_b, 3), ci95=k_ci,
                           table={f"{k[0]}-{k[1]}": v for k, v in cm_b.items()}),
               all_overlap=dict(n=len(rows), po=round(po_all, 3), kappa=round(k_all, 3),
                                table={f"{k[0]}-{k[1]}": v for k, v in cm_all.items()})),
    b_zone=dict(n=len(Bset), positives=sum(1 for a in Bset if truth[a] == "true"), scores=score(Bset)),
    full=dict(n=len(truth), positives=sum(1 for a in truth if truth[a] == "true"), scores=score(set(truth))),
)
json.dump(audit, open(ROOT / "results_main/truth_audit.json", "w"), ensure_ascii=False, indent=2)

# ── 3) review sheet for the 31 AI-adopted labels ─────────────────────────────
adopted = [int(k) for k, v in T["provenance"].items() if v == "照单采纳"]
adopted.sort()
lines = ["# 31 条 AI 采纳标签复核表（P1-1）", "",
         "这些标签来自 `notes/wild-answers-ai.txt`，位于 A 区（三方均判漏洞）30 份 + C 区（三方均判净）1 份。",
         "你只需确认或改判；改判请写 `编号 假` / `编号 真`，全部确认写 `31条全确认`。", ""]
for n in adopted:
    a = n2addr[n]
    lab, why = ai[n]
    src = f"data/wild_raw/{a}.sol"
    nlines = sum(1 for _ in open(ROOT / src, errors="replace")) if (ROOT / src).exists() else 0
    lines += [f"## #{n}  `{a}`  ({cls[a]}, {nlines} 行)", "",
              f"- AI 判定: **{'真' if lab == '真' else '假'}**",
              f"- 理由: {why}",
              f"- 源码: `{src}`",
              "- 复核: [ ] 确认   [ ] 改判 → ______", ""]
(ROOT / "notes/W9-ai-label-review.md").write_text("\n".join(lines), encoding="utf-8")

print("kappa B-zone %.3f (po %.3f) CI %s  n=%d  table=%s" % (k_b, po_b, k_ci, len(bz), dict(cm_b)))
print("kappa all     %.3f (po %.3f) n=%d" % (k_all, po_all, len(rows)))
print("B-zone truth: n=%d vuln=%d" % (len(Bset), audit["b_zone"]["positives"]))
for name, s in audit["b_zone"]["scores"].items():
    print(f"  {name:<26} n={s['n']:2d} TP={s['tp']:2d} FP={s['fp']:2d} FN={s['fn']:2d} P={s['precision']:5.1f} R={s['recall']:5.1f} F1={s['f1']:5.1f}")
print("review sheet -> notes/W9-ai-label-review.md (%d entries)" % len(adopted))
