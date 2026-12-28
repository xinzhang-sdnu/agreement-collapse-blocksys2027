#!/usr/bin/env python3
"""Figure 5 — cost vs. F1: paying more does not buy agreement with truth.

Single-panel scatter at print width: x = measured cost per contract (USD, log
scale), y = F1 on the 73 verified contracts.  Brand icons mark the vendors;
the dashed line is the Pareto frontier (Slither -> Doubao -> Qwen -> DeepSeek),
and two arrows mark the dominated systems (Qwen dominates Kimi, DeepSeek
dominates ERNIE).

Style: brand-logo scatter with direct labels on white canvas, dotted grid
(reference folder bb0723ff), pastel frontier accent; Times serif.
"""
import numpy as np
import matplotlib.pyplot as plt

from figlib import (INK, MUTED, FAINT, BLUE, BLUE_D, RED, RED_L, PURPLE, SAND,
                    CHAR, SCORE, COST, FULL, set_style, clean_axes, place_icon, save)

set_style()

W, H = 4.78, 2.42
fig, ax = plt.subplots(figsize=(W, H))
fig.subplots_adjust(left=0.095, right=0.985, top=0.885, bottom=0.175)
clean_axes(ax, grid="both")

# ---------------------------------------------------------------- data
xs = {m: COST[m][0] for m in COST}
xs["slither"] = 0.0004
ys = {m: SCORE[m]["f1"] for m in list(COST) + ["slither"]}

# Pareto frontier: Slither -> Doubao -> Qwen -> DeepSeek
front = ["slither", "doubao-seed-2-1-lite", "qwen3.8-flash", "deepseek-flash"]
ax.plot([xs[m] for m in front], [ys[m] for m in front], ls=(0, (4, 2.2)),
        color=BLUE_D, lw=0.9, alpha=0.75, zorder=2)
ax.text(0.0044, 70.3, "Pareto frontier", fontsize=6.2, color=BLUE_D, rotation=29,
        rotation_mode="anchor", ha="left", va="bottom", zorder=3)

# dominated systems (cheaper, higher-F1 system exists on the frontier)
ax.text(0.0035, 66.4, "Qwen dominates Kimi", fontsize=6.0, color=PURPLE, ha="left", va="center")
ax.text(0.01165, 72.0, "DeepSeek dominates ERNIE", fontsize=6.0, color=RED, ha="center", va="top")

# markers
for m in COST:
    place_icon(ax, m, xs[m], ys[m], 12.0, zorder=6)
ax.plot([xs["slither"]], [ys["slither"]], marker="o", ms=5.4, color=CHAR, zorder=6)

# labels
lab = {
    "deepseek-flash": (xs["deepseek-flash"], 82.0, "center", "bottom", FULL["deepseek-flash"]),
    "ernie-5.5-flash-preview": (xs["ernie-5.5-flash-preview"] + 0.0004, 74.2, "center", "top", FULL["ernie-5.5-flash-preview"]),
    "qwen3.8-flash": (xs["qwen3.8-flash"] - 0.0001, 71.9, "center", "bottom", FULL["qwen3.8-flash"] + "†"),
    "kimi-k2.6": (xs["kimi-k2.6"] + 0.0002, 59.7, "center", "top", FULL["kimi-k2.6"]),
    "doubao-seed-2-1-lite": (0.00042, 62.4, "left", "bottom", FULL["doubao-seed-2-1-lite"]),
}
for m, (lx, ly, ha, va, txt) in lab.items():
    ax.text(lx, ly, txt, fontsize=6.5, color=INK, ha=ha, va=va, zorder=9)
ax.text(0.00044, 47.3, "Slither · free", fontsize=6.5, color=CHAR, ha="left", va="top", zorder=9)

# price range annotation
ytop = 85.6
ax.annotate("", xy=(xs["doubao-seed-2-1-lite"], ytop), xytext=(xs["ernie-5.5-flash-preview"], ytop),
            arrowprops=dict(arrowstyle="<|-|>", lw=0.7, color=MUTED, shrinkA=0, shrinkB=0,
                            mutation_scale=5), zorder=3)
for xv in (xs["doubao-seed-2-1-lite"], xs["ernie-5.5-flash-preview"]):
    ax.plot([xv, xv], [ytop - 0.5, ytop + 0.5], color=MUTED, lw=0.7, zorder=3)
ax.text(0.00237, ytop + 0.9, "23× price range across the five vendors", fontsize=6.2,
        color=MUTED, ha="center", va="bottom")

ax.set_xscale("log")
ax.set_xlim(0.00032, 0.0205)
ax.set_ylim(44, 88.5)
ax.set_xticks([0.0005, 0.001, 0.002, 0.005, 0.01])
ax.set_xticklabels(["$0.0005", "$0.001", "$0.002", "$0.005", "$0.01"])
ax.xaxis.set_minor_locator(plt.NullLocator())
ax.set_yticks([50, 60, 70, 80])
ax.set_xlabel("Measured cost per contract (USD, log scale)")
ax.set_ylabel("F1 on verified truth (%)")
ax.set_title("Cost buys no systematic gain in F1", loc="left", pad=7)

save(fig, "fig5_cost_f1")
