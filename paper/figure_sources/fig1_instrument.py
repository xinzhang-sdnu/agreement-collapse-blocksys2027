#!/usr/bin/env python3
"""Figure 1 — the evaluation instrument: three properties, one picture.

Style: pastel rounded panels with numbered stage badges (reference folder:
参考4 / 参考2 / 78aac377 / 05dc8fb1).  Each panel maps 1:1 to the paper's
"evaluation instrument with three properties": (1) Realism, (2) Verified
ground truth, (3) Cost accounting.
"""
import numpy as np
import matplotlib.pyplot as plt

from figlib import (STAGE, INK, MUTED, BLUE_D, RED_D, C, MODELS5, COST,
                    set_style, rounded, arrow, save)

set_style()

W, H = 4.78, 2.80
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")

# ---------------------------------------------------------------- header band
rounded(ax, 0.02, 2.30, 4.74, 0.46, fc="#FBF7EE", ec="#CDBD97", lw=0.6, r=0.06)
ax.text(0.12, 2.655, "Systems under test", fontsize=7.4, fontweight="bold", color=INK, va="center")
ax.text(0.12, 2.495,
        "DeepSeek · Qwen · GLM · Kimi · ERNIE · Doubao — 6 Chinese-hosted vendors, "
        "7 model versions, first-party APIs  +  Slither 0.11.6",
        fontsize=6.0, color=INK, va="center")
ax.text(0.12, 2.390,
        "one identical Chinese prompt (p1-zh-json) · thinking modes disabled · "
        "temperature 0 (Kimi 0.6)",
        fontsize=6.0, color=MUTED, va="center")

# ---------------------------------------------------------------- three panels
PY0, PH = 0.05, 2.15
panels = [(0.02, 1.30, 1), (1.40, 1.96, 2), (3.44, 1.32, 3)]
for x0, w, k in panels:
    st = STAGE[k]
    rounded(ax, x0, PY0, w, PH, fc=st["fill"], ec=st["edge"], lw=0.8, r=0.07, z=1)
    ax.add_patch(plt.Circle((x0 + 0.16, PY0 + PH - 0.195), 0.085, fc=st["edge"], ec="none", zorder=4))
    ax.text(x0 + 0.16, PY0 + PH - 0.198, str(k), ha="center", va="center",
            fontsize=7.2, fontweight="bold", color="white", zorder=5)
    ax.text(x0 + 0.29, PY0 + PH - 0.198, ["Realism", "Verified ground truth",
                                          "Cost accounting"][k - 1],
            fontsize=8.0, fontweight="bold", color=st["text"], va="center", zorder=5)

# ---------------- panel 1: datasets
x, cw = 0.09, 1.16
ax.text(x, 1.845, "three datasets of increasing realism", fontsize=6.0, color=MUTED, va="center")
cards = [
    (1.40, 0.36, "SmartBugs curated", "143 contracts · 10 categories", "public benchmark"),
    (1.00, 0.36, "SolidiFI", "350 injected-bug contracts", "50 seeds × 7 bug classes"),
    (0.53, 0.43, "Wild mainnet sample", "99 contracts · 2015–2019", "stratified by year"),
]
for y0, h, t1, t2, t3 in cards:
    rounded(ax, x, y0, cw, h, fc="white", ec="#B9C6D2", lw=0.55, r=0.045, z=2)
    ax.text(x + 0.07, y0 + h - 0.105, t1, fontsize=6.7, fontweight="bold", color=INK, va="center")
    ax.text(x + 0.07, y0 + h - 0.210, t2, fontsize=6.0, color=INK, va="center")
    ax.text(x + 0.07, y0 + 0.075, t3, fontsize=6.0, color=MUTED, va="center", style="italic")
rounded(ax, x, 0.15, cw, 0.29, fc="white", ec="#C0705C", lw=0.6, r=0.045, z=2)
ax.text(x + cw / 2, 0.300, "compile gate → 77 compilable", fontsize=6.0, color=RED_D,
        ha="center", va="center", fontweight="bold")
ax.text(x + cw / 2, 0.210, "22 uncompilable excluded", fontsize=6.0,
        color=MUTED, ha="center", va="center")
arrow(ax, (x + cw / 2, 0.525), (x + cw / 2, 0.445), color="#C0705C", lw=0.7, ms=4.5)

# ---------------- panel 2: ground truth protocol
x2, w2 = 1.47, 1.82
ax.text(x2, 1.845, "built for the wild contracts, which carry no labels", fontsize=6.0,
        color=MUTED, va="center")

rounded(ax, x2, 1.36, w2, 0.38, fc="white", ec="#D8B3A8", lw=0.55, r=0.045, z=2)
ax.text(x2 + 0.07, 1.650, "Dual independent annotation", fontsize=6.7, fontweight="bold", color=INK, va="center")
ax.text(x2 + 0.07, 1.550, "140 records: 65 human + 75 AI · 41 dual-annotated", fontsize=6.0, color=INK, va="center")
ax.text(x2 + 0.07, 1.455, "pre-adjudication agreement 94.6% · κ = 0.877", fontsize=6.0, color=INK, va="center")

arrow(ax, (x2 + w2 / 2, 1.355), (x2 + w2 / 2, 1.305), color="#C0705C", lw=0.7, ms=4.5)

rounded(ax, x2, 0.84, w2, 0.46, fc="white", ec="#D8B3A8", lw=0.55, r=0.045, z=2)
ax.text(x2 + 0.07, 1.210, "Adjudication — three rules fixed in advance", fontsize=6.2,
        fontweight="bold", color=INK, va="center")
ax.text(x2 + 0.07, 1.110, "(1) external exploitability only (criterion A)", fontsize=6.0, color=INK, va="center")
ax.text(x2 + 0.07, 1.020, "(2) compile gate: exclude uncompilable sources", fontsize=6.0, color=INK, va="center")
ax.text(x2 + 0.07, 0.930, "(3) adjudicate, never average — no majority vote", fontsize=6.0, color=INK, va="center")

arrow(ax, (x2 + w2 / 2, 0.835), (x2 + w2 / 2, 0.785), color="#C0705C", lw=0.7, ms=4.5)

rounded(ax, x2, 0.14, w2, 0.64, fc="white", ec="#C0705C", lw=0.9, r=0.045, z=2)
ax.text(x2 + 0.07, 0.690, "Verified truth set", fontsize=6.9, fontweight="bold", color=RED_D, va="center")
ax.text(x2 + 0.07, 0.545, "73 contracts", fontsize=10.2, fontweight="bold", color=RED_D, va="center")
ax.text(x2 + 0.86, 0.560, "= 32 vulnerable + 41 clean", fontsize=6.1, color=INK, va="center")
ax.text(x2 + 0.07, 0.405, "26 excluded: 22 uncompilable, 2 undecidable,", fontsize=6.0,
        color=MUTED, va="center")
ax.text(x2 + 0.07, 0.315, "2 dead code without a pragma", fontsize=6.0, color=MUTED, va="center")
ax.text(x2 + 0.07, 0.205, "all conflicts resolved by rule, not averaged", fontsize=6.0,
        color=INK, va="center", style="italic")

# ---------------- panel 3: cost accounting
x3 = 3.51
ax.text(x3, 1.845, "every call is metered", fontsize=6.0, color=MUTED, va="center")
ax.text(x3, 1.600, "$24.9", fontsize=17.5, fontweight="bold", color="#7A5A17", va="center")
ax.text(x3, 1.390, "total study cost · 4,684 metered calls", fontsize=6.0, color=INK, va="center")
ax.text(x3, 1.270, "tokens · latency · cost per call", fontsize=6.0, color=MUTED, va="center")
ax.plot([x3, x3 + 1.18], [1.195, 1.195], color="#D9C79A", lw=0.5, zorder=3)

# mini log strip of per-contract cost (USD) on the wild set
lo, hi = 0.00040, 0.0140
sx0, sx1, sy = x3 + 0.03, x3 + 1.15, 0.955
logx = lambda v: sx0 + (np.log10(v) - np.log10(lo)) / (np.log10(hi) - np.log10(lo)) * (sx1 - sx0)
ax.plot([sx0, sx1], [sy, sy], color="#B9A46A", lw=0.8, zorder=3)
for m in MODELS5:
    ax.plot([logx(COST[m][0])], [sy], marker="o", ms=3.4, color=C[m], mec="white", mew=0.45, zorder=5)
ax.text((sx0 + sx1) / 2, sy + 0.105, "per-contract cost, USD (log)", fontsize=6.0, color=MUTED,
        ha="center", va="center")
ax.text(sx0, sy - 0.105, "$0.0005", fontsize=6.0, color=MUTED, ha="left", va="center")
ax.text(sx1, sy - 0.105, "$0.0112", fontsize=6.0, color=MUTED, ha="right", va="center")
ax.text(x3, 0.670, "23× range across vendors", fontsize=6.5, fontweight="bold", color="#7A5A17", va="center")
ax.text(x3, 0.555, "cheapest ≠ most precise (Fig. 5)", fontsize=6.0, color=INK, va="center")
ax.text(x3, 0.425, "Slither: free", fontsize=6.0, color=INK, va="center")
ax.text(x3, 0.250, "per-call ledger in the package", fontsize=6.0, color=MUTED,
        va="center", style="italic")

save(fig, "fig1_instrument")
