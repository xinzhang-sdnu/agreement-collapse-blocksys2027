#!/usr/bin/env python3
"""Figure 3 — agreement collapses on real contracts.

(a) Dumbbell: the 10 model pairs shared by the curated benchmark and the wild
    set.  Curated agreement (open circles, all 99.3-100) is compressed to a
    single ceiling point per pair; wild agreement (filled dots) fans out.
(b) Wild-set agreement matrix, ordered into camps, with each system's flag
    rate on the diagonal.

Style: clean white multi-panel chart (bb0723ff) + cream->slate heatmap already
approved for this paper; Times serif.
"""
import itertools

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from figlib import (INK, MUTED, FAINT, BLUE, BLUE_D, RED, PURPLE, GRID, CHAR,
                    WILD, COMPILABLE, CUR_V, MODELS5, NICE, set_style,
                    clean_axes, save)

set_style()

# ---------------------------------------------------------------- data
pairs = []
for a, b in itertools.combinations(MODELS5, 2):
    ck = sorted(set(CUR_V[a]) & set(CUR_V[b]))
    cval = np.mean([CUR_V[a][k] == CUR_V[b][k] for k in ck]) * 100
    wk = sorted(set(WILD[a]) & set(WILD[b]) & COMPILABLE)
    wval = np.mean([WILD[a][k] == WILD[b][k] for k in wk]) * 100
    pairs.append((f"{NICE[a]}–{NICE[b]}", cval, wval))
pairs.sort(key=lambda t: t[2])                      # lowest wild agreement on top
mean_c = np.mean([p[1] for p in pairs])
mean_w = np.mean([p[2] for p in pairs])

# wild matrix in camp order: conservative | aggressive | tool
order = ["deepseek-flash", "ernie-5.5-flash-preview", "qwen3.8-flash",
         "kimi-k2.6", "doubao-seed-2-1-lite", "slither"]
n = len(order)
mat = np.full((n, n), np.nan)
flag = {}
for i in range(n):
    for j in range(n):
        if i == j:
            continue
        a, b = order[i], order[j]
        common = sorted(set(WILD[a]) & set(WILD[b]) & COMPILABLE)
        mat[i, j] = np.mean([WILD[a][k] == WILD[b][k] for k in common]) * 100
for m in order:
    ks = [k for k in COMPILABLE if k in WILD[m]]
    flag[m] = np.mean([WILD[m][k] for k in ks]) * 100

W, H = 4.78, 2.42
fig = plt.figure(figsize=(W, H))
gs = fig.add_gridspec(1, 2, width_ratios=[1.62, 1.0], wspace=0.30,
                      left=0.155, right=0.985, top=0.855, bottom=0.175)

# ================================================================ (a) dumbbell
ax = fig.add_subplot(gs[0, 0])
clean_axes(ax, grid="x")
ypos = np.arange(len(pairs))[::-1]                  # lowest wild on top
ax.axvline(100, color=BLUE, lw=0.6, ls=(0, (3, 2)), zorder=1)
for y, (lab, c, w) in zip(ypos, pairs):
    cross = not ({"DeepSeek", "ERNIE"} <= set(lab.split("–")) or
                 {"Qwen", "Kimi", "Doubao"} <= set(lab.split("–")))
    ax.plot([c, w], [y, y], color="#B9C2CB", lw=0.9, zorder=2, solid_capstyle="round")
    ax.plot([c], [y], marker="o", ms=5.0, mfc="white", mec=BLUE, mew=1.0, zorder=5)
    ax.plot([w], [y], marker="o" if cross else "s", ms=5.4 if cross else 4.8,
            color=RED if cross else PURPLE, mec="white", mew=0.5, zorder=6)
    ax.text(w - 1.6, y, f"{w:.1f}", ha="right", va="center", fontsize=6.2,
            color=RED if cross else PURPLE)
ax.set_yticks(ypos)
ax.set_yticklabels([p[0] for p in pairs], fontsize=6.7)
ax.tick_params(axis="y", length=0, pad=3)
ax.set_xlim(50, 103.5)
ax.set_xticks([50, 60, 70, 80, 90, 100])
ax.set_ylim(-0.7, len(pairs) + 1.55)
ax.set_xlabel("Pairwise verdict agreement (%)")
ax.set_title("(a) Every shared model pair collapses", loc="left", pad=6)
# group brackets (right side)
ax.annotate("", xy=(101.8, ypos[0] + 0.30), xytext=(101.8, ypos[5] - 0.30),
            arrowprops=dict(arrowstyle="-", lw=0.8, color=RED, shrinkA=0, shrinkB=0))
ax.text(102.0, (ypos[0] + ypos[5]) / 2, "cross-camp", rotation=90, ha="left", va="center",
        fontsize=6.0, color=RED)
ax.annotate("", xy=(101.8, ypos[6] + 0.30), xytext=(101.8, ypos[9] - 0.30),
            arrowprops=dict(arrowstyle="-", lw=0.8, color=PURPLE, shrinkA=0, shrinkB=0))
ax.text(102.0, (ypos[6] + ypos[9]) / 2, "within-camp", rotation=90, ha="left", va="center",
        fontsize=6.0, color=PURPLE)
ax.text(50.6, len(pairs) + 1.22,
        f"shared 10 pairs: mean {mean_c:.1f} → {mean_w:.1f} (−{mean_c - mean_w:.1f} pp) · all 15: 70.7",
        fontsize=6.3, color=INK, va="center")
ax.text(50.6, len(pairs) + 0.72, "○ curated   ● wild (cross-camp)   ■ wild (within-camp)",
        fontsize=6.0, color=MUTED, va="center")

# ================================================================ (b) heatmap
ax = fig.add_subplot(gs[0, 1])
cmap = LinearSegmentedColormap.from_list("agree", ["#F7F4ED", "#D9E1EA", "#93A6BA", "#3D4E63"])
m = mat.copy()
np.fill_diagonal(m, np.nan)
im = ax.imshow(m, cmap=cmap, vmin=50, vmax=100)
for i in range(n):
    for j in range(n):
        if i == j:
            ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fc="#F5EBD6", ec="none", zorder=2))
            ax.text(j, i - 0.13, f"{flag[order[i]]:.1f}", ha="center", va="center",
                    fontsize=6.4, color="#7A5A17", zorder=4, fontweight="bold")
            ax.text(j, i + 0.25, "flag%", ha="center", va="center", fontsize=6.0,
                    color="#8A7340", zorder=4)
        else:
            v = mat[i, j]
            ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=6.3,
                    color="white" if v >= 82 else INK, zorder=4)
ax.set_xticks(range(n))
ax.set_xticklabels([NICE[x] for x in order], rotation=42, ha="right",
                   rotation_mode="anchor", fontsize=6.4)
ax.set_yticks(range(n))
ax.set_yticklabels([NICE[x] for x in order], fontsize=6.6)
ax.tick_params(length=0, pad=2.5)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_xticks(np.arange(-0.5, n, 1), minor=True)
ax.set_yticks(np.arange(-0.5, n, 1), minor=True)
ax.grid(which="minor", color="white", lw=1.1)
ax.tick_params(which="minor", length=0)
ax.set_title("(b) Wild set (77 compilable)", loc="left", pad=17)
# camp brackets above the matrix
for (a, b, lab, col) in ((0, 1, "conservative", BLUE_D), (2, 4, "aggressive", PURPLE),
                         (5, 5, "tool", CHAR)):
    ax.plot([a - 0.38, b + 0.38], [-0.68, -0.68], color=col, lw=0.9, clip_on=False)
    ax.text((a + b) / 2, -0.86, lab, ha="center", va="bottom", fontsize=6.0, color=col,
            clip_on=False)

save(fig, "fig3_agreement_collapse")
