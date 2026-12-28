#!/usr/bin/env python3
"""Figure 2 — RQ1 in one view.

(a) Recall on the two public benchmarks is pinned to the ceiling: shown as a
    dot strip (no misleading 0-100 bars), with the 99.3-100 ceiling band.
(b) The only discriminating signal in the same run is the false-positive rate
    on 15 clean contracts (0-67%), which public benchmarks cannot observe.

Style: clean white multi-panel chart (reference folder bb0723ff): dotted grid,
coloured markers, direct labels, no heavy frame; Times serif to match the body.
"""
import numpy as np
import matplotlib.pyplot as plt

from figlib import (INK, MUTED, FAINT, BLUE, BLUE_D, BLUE_L, RED, GRID, MODELS6,
                    FPR, NICE, set_style, clean_axes, save)

set_style()

W, H = 4.78, 1.92
fig = plt.figure(figsize=(W, H))
gs = fig.add_gridspec(1, 2, width_ratios=[1.48, 1.0], wspace=0.46,
                      left=0.075, right=0.985, top=0.865, bottom=0.195)

# ================================================================ (a) ceiling strips
ax = fig.add_subplot(gs[0, 0])
clean_axes(ax, grid="x")

# ceiling band 99.3-100
ax.axvspan(99.3, 100.0, color=BLUE_L, lw=0, zorder=1)
ax.axvline(100.0, color=BLUE, lw=0.7, ls=(0, (3, 2)), zorder=2)
ax.text(99.20, 1.62, "ceiling band\n99.3–100%", ha="right", va="bottom",
        fontsize=6.2, color=BLUE_D, linespacing=1.05)

# curated (143): answered-and-flagged rate per model
cur = {"deepseek-flash": 99.3, "ernie-5.5-flash-preview": 99.3, "qwen3.8-flash": 100.0,
       "kimi-k2.6": 100.0, "doubao-seed-2-1-lite": 100.0, "glm-5.3-flash": 100.0}
# SolidiFI (350): coverage-adjusted recall; dagger = answered < 350
sol = {"deepseek-flash": 99.7, "ernie-5.5-flash-preview": 100.0, "kimi-k2.6": 100.0,
       "qwen3.8-flash": 95.7, "doubao-seed-2-1-lite": 98.3}
cov = {"qwen3.8-flash": False, "doubao-seed-2-1-lite": False}


def strip(vals, y, full=True):
    """stack coincident values vertically so every model stays countable"""
    used = {}
    for m, v in vals.items():
        k = round(v, 1)
        j = used.get(k, 0)
        used[k] = j + 1
        filled = cov.get(m, True) if y < 0.5 else True
        ax.plot([v], [y + 0.13 * j], marker="o" if filled else "D", ms=5.2 if filled else 4.4,
                color=BLUE if filled else "white", mec=BLUE if filled else BLUE,
                mew=0.9 if not filled else 0.6, zorder=6, clip_on=False)


strip(cur, 1.0)
strip(sol, 0.0)
ax.text(95.05, 1.36, "Curated (143)", fontsize=7.4, color=INK, fontweight="bold", va="center")
ax.text(95.05, 1.21, "6 models, 142–143 answered", fontsize=6.1, color=MUTED, va="center")
ax.text(95.05, 0.36, "SolidiFI (350)", fontsize=7.4, color=INK, fontweight="bold", va="center")
ax.text(95.05, 0.21, "3 full-coverage models at 99.7–100%", fontsize=6.1, color=MUTED, va="center")
ax.text(95.05, -0.26, "◊ coverage-adjusted\n(Qwen 335/350, Doubao 345/350)",
        fontsize=6.0, color=MUTED, va="top", linespacing=1.05)

ax.set_xlim(94.9, 101.0)
ax.set_ylim(-0.62, 1.98)
ax.set_xticks([95, 96, 97, 98, 99, 100])
ax.set_yticks([])
ax.spines["left"].set_visible(False)
ax.set_xlabel("Recall on known-vulnerable contracts (%)")
ax.set_title("(a) Public benchmarks: recall pinned to the ceiling", loc="left", pad=6)
ax.text(100.18, 1.30, "0.7 pp\nspread", ha="left", va="center", fontsize=6.0, color=RED,
        linespacing=1.0)

# ================================================================ (b) clean-set FPR
ax = fig.add_subplot(gs[0, 1])
clean_axes(ax, grid="x")
order = sorted(FPR, key=lambda m: FPR[m][0])          # ascending, barh bottom-up
y = np.arange(len(order))
vals = [FPR[m][0] for m in order]
cols = [RED if m == "kimi-k2.6" else "#8FA6BA" for m in order]
ax.barh(y, vals, height=0.56, color=cols, edgecolor="none", zorder=3)
for i, m in enumerate(order):
    v, n = FPR[m]
    lab = f"{v:.1f}" + ("*" if n < 15 else "")
    ax.text(v + 1.6, i, lab, va="center", ha="left", fontsize=7.0,
            color=RED if m == "kimi-k2.6" else INK)
ax.set_yticks(y)
ax.set_yticklabels([NICE[m] for m in order], fontsize=7.2)
ax.set_xlim(0, 80)
ax.set_xticks([0, 20, 40, 60])
ax.set_xlabel("False-positive rate on 15 clean contracts (%)")
ax.set_title("(b) Clean contracts: a 0–67% spread", loc="left", pad=6)
ax.tick_params(axis="y", length=0, pad=2.5)
ax.set_ylim(-0.55, 5.55)

save(fig, "fig2_rq1_ceiling")
