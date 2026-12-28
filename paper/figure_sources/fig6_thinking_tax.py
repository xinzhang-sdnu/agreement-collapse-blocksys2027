#!/usr/bin/env python3
"""Figure 6 — the thinking tax: verdicts stay put, resources multiply.

(a) 143-contract unit chart: switching thinking mode on flips 0/143 verdicts
    for Kimi K2.6 and 1/143 for Doubao Seed 2.1.
(b) The same switch multiplies output tokens, cost per call and latency by
    2-70x (log scale), with the 1x "no change" line for reference.

Style: clean white multi-panel chart with dotted grid, coloured dots and
direct labels (reference folder bb0723ff); pastel accents; Times serif.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from figlib import (INK, MUTED, FAINT, BLUE_D, RED, RED_L, PURPLE, PURPLE_L, GRID,
                    ABL, set_style, clean_axes, save)

set_style()

KIMI = "#2B8BE0"
DOUBAO = "#7B5BD6"

W, H = 4.78, 2.20
fig = plt.figure(figsize=(W, H))
gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.12], wspace=0.34,
                      left=0.035, right=0.985, top=0.86, bottom=0.165)

# ================================================================ (a) unit chart
ax = fig.add_subplot(gs[0, 0])
ax.set_axisbelow(True)
ax.tick_params(length=0, labelbottom=False, labelleft=False)
for s in ax.spines.values():
    s.set_visible(False)

NCOL = 48
idx = np.arange(143)
col = idx % NCOL
row = idx // NCOL
flipped = {"Kimi": set(ABL["Kimi"]["flips"]), "Doubao": set(ABL["Doubao"]["flips"])}

blocks = {
    "Kimi": dict(top=5.0, col=KIMI, name="Kimi K2.6", nflip=len(flipped["Kimi"])),
    "Doubao": dict(top=1.6, col=DOUBAO, name="Doubao Seed 2.1", nflip=len(flipped["Doubao"])),
}
for tag, b in blocks.items():
    ys = b["top"] - row * 0.62
    # every contract is a dot; the first nflip dots (in sorted order) are flips
    ax.scatter(col, ys, s=7.0, color="#C4CDD6", lw=0, zorder=3)
    if b["nflip"]:
        ax.scatter(col[:b["nflip"]], ys[:b["nflip"]], s=11.0, color=RED, lw=0, zorder=5)
        ax.annotate("flipped: integer_overflow_benign_1", xy=(0, ys[0]),
                    xytext=(2.0, -0.15), fontsize=6.0, color=RED, va="top", ha="left",
                    zorder=6,
                    arrowprops=dict(arrowstyle="-", lw=0.6, color=RED, shrinkA=1, shrinkB=2))
    ax.text(-0.4, b["top"] + 0.62, f"{b['name']}  —  {b['nflip']} of 143 verdicts change",
            fontsize=6.7, color=INK, ha="left", va="center", fontweight="bold")

ax.set_xlim(-0.8, NCOL - 0.2)
ax.set_ylim(-1.55, 6.35)
ax.set_title("(a) Thinking mode: verdicts stay put", loc="left", pad=6, x=-0.02)

# ================================================================ (b) multipliers
ax = fig.add_subplot(gs[0, 1])
clean_axes(ax, grid="x")
ax.set_axisbelow(True)

metrics = [("Output tokens", "out_x"), ("Cost per call", "cost_x"), ("Latency", "lat_x")]
yy = np.arange(len(metrics))[::-1]
ax.axvline(1.0, color=FAINT, lw=0.7, ls=(0, (3, 2)), zorder=1)
ax.text(1.05, -0.44, "no change", fontsize=6.0, color=FAINT, ha="left", va="center")

for y, (lab, key) in zip(yy, metrics):
    for tag, off, col in (("Kimi", 0.17, KIMI), ("Doubao", -0.17, DOUBAO)):
        v = ABL[tag][key]
        ax.plot([1.0, v], [y + off, y + off], color=col, lw=0.9, alpha=0.55, zorder=2,
                solid_capstyle="round")
        ax.plot([v], [y + off], marker="o" if tag == "Kimi" else "s",
                ms=5.2 if tag == "Kimi" else 4.7, color=col, mec="white", mew=0.5, zorder=5)
        ax.text(v * 1.13, y + off, f"{v:.1f}×", fontsize=6.6, color=col, ha="left", va="center",
                fontweight="bold" if tag == "Doubao" else "normal", zorder=6)

ax.set_xscale("log")
ax.set_xlim(0.92, 220)
ax.set_ylim(-0.55, 3.12)
ax.set_xticks([1, 2, 5, 10, 20, 50, 100])
ax.set_xticklabels(["1×", "2×", "5×", "10×", "20×", "50×", "100×"])
ax.xaxis.set_minor_locator(plt.NullLocator())
ax.set_yticks(yy)
ax.set_yticklabels([m[0] for m in metrics], fontsize=7.2)
ax.tick_params(axis="y", length=0, pad=3)
ax.set_xlabel("Thinking ÷ non-thinking (log scale)")
ax.set_title("(b) …while resources multiply", loc="left", pad=6)

# legend (two series)
handles = [Line2D([0], [0], marker="o", color="none", markerfacecolor=KIMI, markersize=5,
                  markeredgecolor="white", label="Kimi K2.6"),
           Line2D([0], [0], marker="s", color="none", markerfacecolor=DOUBAO, markersize=4.7,
                  markeredgecolor="white", label="Doubao Seed 2.1")]
ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(-0.015, 0.995), ncol=2, frameon=False,
          fontsize=6.3, handletextpad=0.25, borderaxespad=0.0, columnspacing=0.9)

save(fig, "fig6_thinking_tax")
