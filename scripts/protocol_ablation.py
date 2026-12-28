#!/usr/bin/env python3
"""真值协议消融（零 API 成本）：三闸各贡献多少。

三组分析，全部复用现有 records，不产生新调用：
  1) compile gate : 22 份不可编译 vs 77 份可编译的 flag rate（保守/激进阵营是否被抹平）
  2) adjudication : 六系统多数投票伪标签 vs 规则裁决真值（差多少份、排名是否翻转）
  3) criterion A  : 放宽口径重打分
       B1 = A + owner-gated / locked-ETH / griefing / rule-trap（11 份 clean 翻为 vuln）
       B2 = B1 + approve-race 条件式弱点 + 非可利用的代码级模式缺陷（再 5 份）
     翻转清单逐条来自 notes/wild-answers-ai.txt 的标注理由，见 FLIPS。

输出: results_main/protocol_ablation.json
"""
import glob
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T = json.load(open(ROOT / "data/wild_truth_merged.json"))
R = json.load(open(ROOT / "data/wild_review.json"))
n2addr = {i + 1: r["contract"] for i, r in enumerate(R)}
truth = {int(k): (T["truth"][n2addr[int(k)]] == "true") for k in T["numbers"]}
compilable = set(T["truth"]) | {a for a, w in T["excluded"].items() if "不可编译" not in w}
uncompilable = {a for a, w in T["excluded"].items() if "不可编译" in w}

MODELS = [
    ("deepseek-flash", "DeepSeek-V4.1-Flash"),
    ("ernie-5.5-flash-preview", "ERNIE-5.5-Flash"),
    ("qwen3.8-flash", "Qwen3.8-Flash"),
    ("kimi-k2.6", "Kimi K2.6"),
    ("doubao-seed-2-1-lite", "Doubao Seed 2.1 Lite"),
]
SLI = ("slither", "Slither (High/Med)")
NAMES = dict(MODELS + [SLI])

# ── 口径放宽的翻转清单（编号 → 类别；依据 notes/wild-answers-ai.txt）────────────
FLIPS_B1 = {
    7: "locked-ETH (payable fallback, no withdrawal path)",
    8: "locked-ETH (payable constructor+fallback, no withdrawal path)",
    12: "griefing (unbounded array push, gas griefing only)",
    13: "locked-ETH",
    16: "locked-ETH",
    19: "owner-gated (owner can swap token address; admin-only unchecked call)",
    21: "owner-gated (owner can transferOwnership to zero address)",
    57: "owner-gated (underflow triggerable only by owner)",
    78: "rule-trap (buyers forfeit ETH when minimum goal unmet)",
    82: "owner-gated (mintToken overflow, onlyOwner)",
    94: "owner-gated (mint overflow, admin-only)",
}
FLIPS_B2_EXTRA = {
    25: "conditional approve-race (needs second user approval)",
    43: "conditional approve-race",
    47: "conditional approve-race",
    84: "non-exploitable pattern (CEI violation, transfer 2300-gas stipend)",
    97: "masked code-level defect (ordering bug shadowed by parent check)",
}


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
                x.get("impact") in ("High", "Medium") for x in r["results"].get("detectors", [])
            )
    return d


V = {m: load_wild(m) for m, _ in MODELS}
V[SLI[0]] = load_slither()


def score(labels):
    out = {}
    for m, name in MODELS + [SLI]:
        ks = [n for n in labels if n2addr[n] in V[m]]
        tp = sum(1 for n in ks if labels[n] and V[m][n2addr[n]])
        fn = sum(1 for n in ks if labels[n] and not V[m][n2addr[n]])
        fp = sum(1 for n in ks if not labels[n] and V[m][n2addr[n]])
        tn = sum(1 for n in ks if not labels[n] and not V[m][n2addr[n]])
        p = tp / (tp + fp) * 100 if tp + fp else 0
        r = tp / (tp + fn) * 100 if tp + fn else 0
        out[name] = dict(n=len(ks), tp=tp, fp=fp, fn=fn, tn=tn,
                         precision=round(p, 1), recall=round(r, 1),
                         f1=round(2 * p * r / (p + r), 1) if p + r else 0)
    return out


res = {"n_truth": len(truth), "flips": {"B1": FLIPS_B1, "B2_extra": FLIPS_B2_EXTRA}}

# 1) compile gate
gate = {}
for m, name in MODELS + [SLI]:
    row = {}
    for tag, S in (("compilable", compilable), ("uncompilable", uncompilable)):
        ks = [a for a in S if a in V[m]]
        row[tag] = dict(n=len(ks), flagged=sum(1 for a in ks if V[m][a]),
                        rate=round(sum(1 for a in ks if V[m][a]) / len(ks) * 100, 1) if ks else None)
    gate[name] = row
res["compile_gate"] = gate

# 2) adjudication vs majority vote (six systems; ties excluded from label)
majority, ties = {}, []
for n in truth:
    a = n2addr[n]
    votes = [V[m][a] for m in V if a in V[m]]
    s = sum(votes)
    if s * 2 == len(votes):
        majority[n] = None
        ties.append(n)
    else:
        majority[n] = s * 2 > len(votes)
disagree = [n for n in truth if majority[n] is not None and majority[n] != truth[n]]
res["majority_vote"] = {
    "ties": ties,
    "disagree": disagree,
    "disagree_all_truth_clean": all(not truth[n] for n in disagree),
    "scores_vs_majority": score(majority),
}

# 3) criterion sensitivity
lab_A = dict(truth)
lab_B1 = dict(truth)
for n in FLIPS_B1:
    lab_B1[n] = True
lab_B2 = dict(lab_B1)
for n in FLIPS_B2_EXTRA:
    lab_B2[n] = True
res["criterion"] = {
    "A": dict(positives=sum(lab_A.values()), scores=score(lab_A)),
    "B1": dict(positives=sum(lab_B1.values()), scores=score(lab_B1)),
    "B2": dict(positives=sum(lab_B2.values()), scores=score(lab_B2)),
}

json.dump(res, open(ROOT / "results_main" / "protocol_ablation.json", "w"),
          ensure_ascii=False, indent=2)

print("== compile gate ==")
for name, row in gate.items():
    c, u = row["compilable"], row["uncompilable"]
    print(f"  {name:<24} comp {c['flagged']:2d}/{c['n']:2d} ({c['rate']:5.1f}%)   "
          f"uncomp {u['flagged']:2d}/{u['n']:2d} ({u['rate'] if u['rate'] is not None else '--'})")
print(f"\n== majority vote: {len(disagree)} disagree / {len(ties)} ties / 73; "
      f"all truth-clean={res['majority_vote']['disagree_all_truth_clean']} ==")
for name in [n for _, n in MODELS + [SLI]]:
    a = res["criterion"]["A"]["scores"][name]
    mv = res["majority_vote"]["scores_vs_majority"][name]
    print(f"  {name:<24} truth-F1 {a['f1']:5.1f}   majority-F1 {mv['f1']:5.1f}")
print("\n== criterion sensitivity (F1 / recall) ==")
for tag in ("A", "B1", "B2"):
    c = res["criterion"][tag]
    print(f"  {tag} (positives={c['positives']}): " + "  ".join(
        f"{n.split()[0]} {c['scores'][n]['f1']:.1f}/{c['scores'][n]['recall']:.1f}"
        for _, n in MODELS + [SLI]))
