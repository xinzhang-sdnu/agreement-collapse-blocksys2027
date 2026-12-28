#!/usr/bin/env python3
"""Figure 4 — verified truth separates the systems into two tiers.

(a) Precision-recall frontier with F1 contours, brand-logo markers and pastel
    tier cards (top tier vs aggressive camp vs static baseline).
(b) F1 with 95% bootstrap CIs, showing the tier structure and the wide CIs.

Style: brand-logo scatter with soft pastel zone cards (paper identity + the
reference folder's pastel panels); Times serif.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib import patheffects

from figlib import (INK, MUTED, FAINT, BLUE, BLUE_D, RED, RED_D, RED_L, PURPLE,
                    PURPLE_D, PURPLE_L, SAND, CHAR, SCORE, F1_CI, NICE, MODELS5,
                    set_style, clean_axes, place_icon, save)

set_style()

W, H = 4.78, 2.50
fig = plt.figure(figsize=(W, H))
gs = fig.add_gridspec(1, 2, width_ratios=[1.50, 1.0], wspace=0.44,
                      left=0.075, right=0.99, top=0.885, bottom=0.155)

# ================================================================ (a) PR frontier
ax = fig.add_subplot(gs[0, 0])
clean_axes(ax, grid="both")

# F1 contours
Rs = np.linspace(30, 100.5, 400)
for f in (50, 60, 70, 80):
    with np.errstate(divide="ignore", invalid="ignore"):
        P = f * Rs / (2 * Rs - f)
    m = (P >= 34) & (P <= 78)
    ax.plot(Rs[m], P[m], ls=(0, (1.2, 2.0)), color="#AEB6BE", lw=0.6, zorder=1)
# label three contours along the curve
for f, lx, ly, rot in ((50, 72.0, 39.0, -16), (60, 75.5, 49.3, -23), (70, 77.5, 63.4, -33.5)):
    ax.text(lx, ly, f"$F_1$={f}", fontsize=6.0, color=FAINT, ha="left", va="bottom",
            rotation=rot, rotation_mode="anchor", zorder=3,
            path_effects=[patheffects.withStroke(linewidth=2.2, foreground="white")])

# pastel tier cards
def card(x0, y0, w, h, fc, ec, label, lx, ly, col, ha="left"):
    p = FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0,rounding_size=1.6",
                       fc=fc, ec=ec, lw=0.7, ls=(0, (3.5, 2.2)), zorder=2, alpha=0.75)
    ax.add_patch(p)
    ax.text(lx, ly, label, fontsize=6.2, fontweight="bold", color=col, ha=ha, va="top",
            zorder=8)

card(81.5, 62.6, 30.0, 11.9, RED_L, "#DBA99C", "top tier", 110.4, 73.7, RED_D, ha="right")
card(86.6, 39.2, 24.9, 20.0, PURPLE_L, "#BEB2D8", "aggressive camp", 87.6, 58.5, PURPLE_D)

# markers: brand icons at the true positions
for m in ("deepseek-flash", "ernie-5.5-flash-preview", "qwen3.8-flash",
          "kimi-k2.6", "doubao-seed-2-1-lite"):
    s = SCORE[m]
    place_icon(ax, m, s["r"], s["p"], 8.6, zorder=6)
sl = SCORE["slither"]
ax.plot([sl["r"]], [sl["p"]], marker="o", ms=5.2, color=CHAR, mec="none", zorder=6)

# labels
lab = {
    "deepseek-flash": (100.2, 64.9, "center", "top", "DeepSeek (80.0)", True),
    "ernie-5.5-flash-preview": (89.0, 70.2, "center", "bottom", "ERNIE (76.7)", True),
    "qwen3.8-flash": (97.7, 53.5, "right", "center", "Qwen† (69.7)", False),
    "kimi-k2.6": (100.0, 47.1, "center", "bottom", "Kimi (62.1)", False),
    "doubao-seed-2-1-lite": (95.4, 41.6, "center", "top", "Doubao (60.2)", False),
}
for m, (lx, ly, ha, va, txt, bold) in lab.items():
    ax.text(lx, ly, txt, fontsize=6.4, color=INK if bold else MUTED, ha=ha, va=va,
            fontweight="bold" if bold else "normal", zorder=9)
ax.text(62.5, 39.4, "Slither (49.4)", fontsize=6.4, color=MUTED, ha="center", va="top", zorder=9)

ax.set_xlim(55, 113.5)
ax.set_ylim(36, 76.5)
ax.set_xticks([60, 70, 80, 90, 100])
ax.set_yticks([40, 50, 60, 70])
ax.set_xlabel("Recall on verified truth (%)")
ax.set_ylabel("Precision on verified truth (%)")
ax.set_title("(a) Precision–recall frontier on 73 verified contracts", loc="left", pad=6)

# ================================================================ (b) F1 with CI
ax = fig.add_subplot(gs[0, 1])
clean_axes(ax, grid="x")
order = ["deepseek-flash", "ernie-5.5-flash-preview", "qwen3.8-flash",
         "kimi-k2.6", "doubao-seed-2-1-lite", "slither"]
y = np.arange(len(order))[::-1]
ax.axhspan(y[1] - 0.42, y[0] + 0.42, color=RED_L, alpha=0.55, lw=0, zorder=0)
ax.axhspan(y[4] - 0.42, y[2] + 0.42, color=PURPLE_L, alpha=0.7, lw=0, zorder=0)
for yi, m in zip(y, order):
    f = SCORE[m]["f1"]
    lo, hi = F1_CI[m]
    col = RED if m in ("deepseek-flash", "ernie-5.5-flash-preview") else (
        PURPLE if m != "slither" else CHAR)
    ax.plot([lo, hi], [yi, yi], color=col, lw=1.2, solid_capstyle="round", zorder=3)
    ax.plot([lo, lo], [yi - 0.09, yi + 0.09], color=col, lw=0.8, zorder=3)
    ax.plot([hi, hi], [yi - 0.09, yi + 0.09], color=col, lw=0.8, zorder=3)
    ax.plot([f], [yi], marker="o", ms=4.6, color=col, mec="white", mew=0.6, zorder=5)
    ax.text(91.5, yi + 0.12, f"{f:.1f}", fontsize=6.6, fontweight="bold", color=col,
            ha="left", va="center")
    ax.text(91.5, yi - 0.20, f"{lo:.1f}–{hi:.1f}", fontsize=6.0, color=MUTED,
            ha="left", va="center")
ax.set_yticks(y)
ax.set_yticklabels([NICE[m] + ("†" if m == "qwen3.8-flash" else "") for m in order],
                   fontsize=6.7)
ax.tick_params(axis="y", length=0, pad=2.5)
ax.set_xlim(30, 112)
ax.set_ylim(-0.6, len(order) - 0.4)
ax.set_xticks([30, 45, 60, 75, 90])
ax.set_xlabel("F1 on verified truth (%)")
ax.set_title("(b) F1 with 95% bootstrap CI", loc="left", pad=6)

save(fig, "fig4_truth_frontier")
