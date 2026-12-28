#!/usr/bin/env python3
"""Figure 6 — the thinking tax: verdicts stay put, resources multiply.

(a) Each of the 143 curated contracts is one cell; the strip for "thinking off"
    and the strip for "thinking on" are shown one above the other for each
    model.  The two strips are identical except one cell for Doubao Seed 2.1.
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

# ================================================================ (a) verdict strips
ax = fig.add_subplot(gs[0, 0])
ax.set_axisbelow(True)
ax.tick_params(length=0, labelbottom=False, labelleft=False)
for s in ax.spines.values():
    s.set_visible(False)

VULN, CLEAN, CLEAN_EC = "#5B6E82", "#F0E9DA", "#B9AB8F"
CW, CH = 0.66, 0.56                    # cell width / strip height (data units)

rows = [("Kimi", "off", "verdict_b", 8.55),
        ("Kimi", "on", "verdict_t", 7.50),
        ("Doubao", "off", "verdict_b", 5.25),
        ("Doubao", "on", "verdict_t", 4.20)]
headers = [("Kimi", 9.60, "Kimi K2.6 — 0 of 143 verdicts change"),
           ("Doubao", 6.30, "Doubao Seed 2.1 — 1 of 143 verdicts change")]

for tag, cond, key, yc in rows:
    for i, k in enumerate(ABL[tag]["order"]):
        v = ABL[tag][key][k]
        ax.add_patch(plt.Rectangle((i, yc - CH / 2), CW, CH,
                     fc=VULN if v else CLEAN, ec="none" if v else CLEAN_EC,
                     lw=0 if v else 0.35, zorder=3))
    ax.text(-0.9, yc, cond, fontsize=6.0, color=MUTED, ha="right", va="center")
for _, yh, txt in headers:
    ax.text(0, yh, txt, fontsize=6.5, color=INK, ha="left", va="center", fontweight="bold")

# mark the single flipped cell on the Doubao "on" strip
fi = ABL["Doubao"]["order"].index(ABL["Doubao"]["flips"][0])
y_on = 4.20
ax.add_patch(plt.Rectangle((fi - 0.42, y_on - CH / 2 - 0.16), CW + 0.84, CH + 0.32,
                           fill=False, ec=RED, lw=0.8, zorder=7, clip_on=False))
ax.plot([fi + CW / 2, fi + CW / 2], [y_on - CH / 2 - 0.16, 3.30], color=RED, lw=0.6, zorder=6)
ax.text(0, 2.95, "flipped: integer_overflow_benign_1", fontsize=6.0, color=RED,
        ha="left", va="center")
ax.text(0, 2.25, "vulnerable → clean", fontsize=6.0, color=RED, ha="left", va="center")

# legend
ly = 0.85
ax.add_patch(plt.Rectangle((0, ly - 0.16), 2.2, 0.32, fc=VULN, ec="none"))
ax.text(3.2, ly, "vulnerable", fontsize=6.0, color=MUTED, ha="left", va="center")
ax.add_patch(plt.Rectangle((35.2, ly - 0.16), 2.2, 0.32, fc=CLEAN, ec=CLEAN_EC, lw=0.35))
ax.text(38.4, ly, "clean", fontsize=6.0, color=MUTED, ha="left", va="center")
ax.text(55.5, ly, "·  each cell = one contract", fontsize=6.0, color=MUTED,
        ha="left", va="center")

ax.set_xlim(-9.5, 143.4)
ax.set_ylim(0, 10.2)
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
        ax.text(v * 1.13, y + off, f"{v:.1f}×", fontsize=6.6, color=col, ha="left",
                va="center", fontweight="bold" if tag == "Doubao" else "normal", zorder=6,
                bbox=dict(boxstyle="square,pad=0.12", fc="white", ec="none"))

ax.set_xscale("log")
ax.set_xlim(0.95, 170)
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
