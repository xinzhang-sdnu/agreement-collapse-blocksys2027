"""Shared style + data helpers for the redesigned BlockSys'2027 figure suite.

Style sources (from the design reference set):
  - pastel rounded panels, numbered stage badges, dashed group borders
    (参考4, 参考2, 78aac377, 05dc8fb1, 136eed57)
  - clean white multi-panel charts with dotted grids, coloured markers and
    direct labels (bb0723ff)
  - brand-logo scatter markers with direct labels and soft zone cards
    (paper identity + pastel tints from the reference set)

All figures are drawn at final print width (4.78 in = LNCS textwidth) so the
point sizes below are the sizes the reader sees in the PDF.
"""
import glob
import itertools
import json
import os
from pathlib import Path

import fitz
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


def find_root():
    p = Path(__file__).resolve()
    for parent in p.parents:
        if (parent / "data" / "wild_truth_merged.json").exists():
            return parent
    raise RuntimeError("project root not found")


ROOT = find_root()
ICONS = ROOT / "paper" / "figures" / "icons"

# ---------------------------------------------------------------- palette
INK = "#1F2A33"
MUTED = "#5E6B76"
FAINT = "#8A959E"
GRID = "#D5D9DE"

BLUE = "#2C6E9B"        # public benchmark / curated
BLUE_D = "#1B4F72"
BLUE_L = "#E4EEF6"      # pastel panel fill
RED = "#C8553D"         # wild contracts / highlight (terracotta)
RED_D = "#9E3F2C"
RED_L = "#F8E5DF"
SAND = "#C9962E"
SAND_L = "#FAF2DF"
PURPLE = "#7B6AA6"      # aggressive camp
PURPLE_D = "#5D4E86"
PURPLE_L = "#EFEBF7"
SAGE = "#6F8F6A"
SAGE_L = "#E9F0E6"
CHAR = "#3A3A3A"        # Slither / static baseline

# pastel accents for schematic stages (muted, from the reference folder)
STAGE = {
    1: dict(fill="#E4EEF6", edge="#5B87A8", text="#1B4F72"),
    2: dict(fill="#F8E5DF", edge="#C0705C", text="#8E3A28"),
    3: dict(fill="#FAF2DF", edge="#C29A4E", text="#7A5A17"),
}

FULL = {
    "deepseek-flash": "DeepSeek-V4.1-Flash-1214",
    "ernie-5.5-flash-preview": "ERNIE-5.5-Flash",
    "qwen3.8-flash": "Qwen3.8-Flash",
    "kimi-k2.6": "Kimi K2.6",
    "doubao-seed-2-1-lite": "Doubao Seed 2.1 Lite",
    "glm-5.3-flash": "GLM-5.3-Flash",
    "slither": "Slither",
}
NICE = {
    "deepseek-flash": "DeepSeek",
    "ernie-5.5-flash-preview": "ERNIE",
    "qwen3.8-flash": "Qwen",
    "kimi-k2.6": "Kimi",
    "doubao-seed-2-1-lite": "Doubao",
    "glm-5.3-flash": "GLM",
    "slither": "Slither",
}
C = {
    "deepseek-flash": "#4A6BF5",
    "ernie-5.5-flash-preview": "#2F6BFF",
    "qwen3.8-flash": "#5B6BD6",
    "kimi-k2.6": "#2B8BE0",
    "doubao-seed-2-1-lite": "#7B5BD6",
    "glm-5.3-flash": "#6C7A89",
    "slither": CHAR,
}
ICON_NAME = {
    "deepseek-flash": "deepseek-color",
    "ernie-5.5-flash-preview": "wenxin-color",
    "kimi-k2.6": "kimi-color",
    "doubao-seed-2-1-lite": "doubao-color",
    "qwen3.8-flash": "qwen-color",
    "glm-5.3-flash": "zhipu-color",
}

MODELS5 = ["deepseek-flash", "ernie-5.5-flash-preview", "qwen3.8-flash",
           "kimi-k2.6", "doubao-seed-2-1-lite"]
MODELS6 = ["deepseek-flash", "qwen3.8-flash", "glm-5.3-flash",
           "ernie-5.5-flash-preview", "kimi-k2.6", "doubao-seed-2-1-lite"]
CATS = ["access_control", "arithmetic", "bad_randomness", "denial_of_service",
        "front_running", "other", "reentrancy", "short_addresses",
        "time_manipulation", "unchecked_low_level_calls"]
PRICES = {"deepseek-flash": (1.0, 4.0), "qwen3.8-flash": (0.8, 2.7),
          "kimi-k2.6": (6.5, 27.0), "ernie-5.5-flash-preview": (2.0, 8.0),
          "doubao-seed-2-1-lite": (0.8, 2.7)}
RATE = 7.1  # CNY per USD, paper convention

# 95% percentile bootstrap CIs reported in Table 3 (10,000 resamples)
F1_CI = {
    "deepseek-flash": (69.6, 88.6),
    "ernie-5.5-flash-preview": (64.6, 86.2),
    "qwen3.8-flash": (55.7, 81.1),
    "kimi-k2.6": (50.5, 72.6),
    "doubao-seed-2-1-lite": (47.9, 70.8),
    "slither": (34.8, 62.1),
}


def set_style():
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "Times", "STIX Two Text", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 7.4,
        "axes.labelsize": 7.8,
        "axes.titlesize": 8.2,
        "xtick.labelsize": 7.2,
        "ytick.labelsize": 7.2,
        "legend.fontsize": 7.0,
        "axes.edgecolor": INK,
        "axes.labelcolor": INK,
        "axes.linewidth": 0.7,
        "xtick.color": INK,
        "ytick.color": INK,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 2.4,
        "ytick.major.size": 2.4,
        "xtick.minor.size": 0,
        "ytick.minor.size": 0,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "savefig.dpi": 400,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "axes.unicode_minus": False,
    })


def soft_grid(ax, axis="both", which="major"):
    ax.set_axisbelow(True)
    kw = dict(color=GRID, linewidth=0.5, linestyle=(0, (1.2, 2.0)), zorder=0)
    if axis in ("both", "x"):
        ax.xaxis.grid(True, which=which, **kw)
    if axis in ("both", "y"):
        ax.yaxis.grid(True, which=which, **kw)


def clean_axes(ax, grid="both", frame=False):
    """White canvas chart: dotted grid, thin spines (left/bottom only)."""
    soft_grid(ax, grid)
    ax.tick_params(which="both", length=2.2, width=0.6, colors=INK, pad=2.5)
    if frame:
        for s in ax.spines.values():
            s.set_visible(True)
            s.set_color(INK)
            s.set_linewidth(0.7)
    else:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)


def rounded(ax, x0, y0, w, h, fc="none", ec="none", lw=0.7, r=0.06, ls="-", z=1, alpha=1.0):
    """Rounded rectangle in data coordinates (schematic axes use inches)."""
    p = FancyBboxPatch((x0 + r, y0 + r), w - 2 * r, h - 2 * r,
                       boxstyle=f"round,pad={r}", linewidth=lw, edgecolor=ec,
                       facecolor=fc, linestyle=ls, zorder=z, alpha=alpha,
                       mutation_aspect=1.0)
    ax.add_patch(p)
    return p


def arrow(ax, p0, p1, color=MUTED, lw=0.8, style="-|>", ms=5.0, z=3, ls="-"):
    a = FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=ms,
                        linewidth=lw, color=color, zorder=z, shrinkA=0, shrinkB=0,
                        linestyle=ls)
    ax.add_patch(a)


_ICON_PX = 256
_icon_cache = {}


def icon_rgba(key):
    if key not in _icon_cache:
        doc = fitz.open(str(ICONS / f"{ICON_NAME[key]}.svg"))
        pix = doc[0].get_pixmap(matrix=fitz.Matrix(_ICON_PX / 12, _ICON_PX / 12), alpha=True)
        arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n).copy()
        if pix.n == 3:
            arr = np.dstack([arr, np.full(arr.shape[:2], 255, np.uint8)])
        _icon_cache[key] = arr
    return _icon_cache[key]


def place_icon(ax, key, x, y, size_pt, zorder=6):
    zoom = size_pt / _ICON_PX
    ab = AnnotationBbox(OffsetImage(icon_rgba(key), zoom=zoom, resample=True),
                        (x, y), frameon=False, pad=0, box_alignment=(0.5, 0.5),
                        zorder=zorder, annotation_clip=False)
    ax.add_artist(ab)


def save(fig, name):
    out = Path(os.environ["FIGURE_OUT"])
    fig.savefig(out, bbox_inches="tight", pad_inches=0.02)
    fig.savefig(out.with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.02)
    fig.savefig(out.with_suffix(".svg"), bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


# ---------------------------------------------------------------- data
def _truth():
    truth_d = json.load(open(ROOT / "data/wild_truth_merged.json"))
    truth = {k: (v == "true") for k, v in truth_d["truth"].items()}
    compilable = set(truth) | {a for a, w in truth_d["excluded"].items() if "不可编译" not in w}
    return truth, compilable


TRUTH, COMPILABLE = _truth()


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
            d[Path(f).stem] = any(x.get("impact") in ("High", "Medium")
                                  for x in r["results"].get("detectors", []))
    return d


WILD = {m: load_wild(m) for m in MODELS5}
WILD["slither"] = load_slither()


def load_curated(m):
    d = {}
    for c in CATS:
        for f in glob.glob(str(ROOT / f"results_main/{m}/{c}/*.json")):
            r = json.load(open(f))
            if r.get("state") == "ok":
                d[(c, Path(r["file"]).stem)] = r
    return d


CUR = {m: load_curated(m) for m in MODELS6}
CUR_V = {m: {k: bool((r.get("verdict") or {}).get("vulnerable")) for k, r in CUR[m].items()}
         for m in MODELS6}


def pairwise(mdict, keys):
    ms = list(mdict)
    mat = np.full((len(ms), len(ms)), np.nan)
    for i, j in itertools.combinations(range(len(ms)), 2):
        a, b = ms[i], ms[j]
        common = sorted(set(mdict[a]) & set(mdict[b]) & keys)
        if not common:
            continue
        mat[i, j] = mat[j, i] = np.mean([mdict[a][k] == mdict[b][k] for k in common]) * 100
    return ms, mat


MS_C, MAT_C = pairwise(CUR_V, set().union(*[set(v) for v in CUR_V.values()]))
MS_W, MAT_W = pairwise(WILD, COMPILABLE)
PAIRS_C = [MAT_C[i, j] for i, j in itertools.combinations(range(len(MS_C)), 2)
           if not np.isnan(MAT_C[i, j])]
PAIRS_W = [MAT_W[i, j] for i, j in itertools.combinations(range(len(MS_W)), 2)
           if not np.isnan(MAT_W[i, j])]


def scores():
    sc = {}
    for m in MODELS5 + ["slither"]:
        v = WILD[m]
        judged = [k for k in TRUTH if k in v]
        tp = sum(1 for k in judged if TRUTH[k] and v[k])
        fn = sum(1 for k in judged if TRUTH[k] and not v[k])
        fp = sum(1 for k in judged if not TRUTH[k] and v[k])
        tn = sum(1 for k in judged if not TRUTH[k] and not v[k])
        sc[m] = dict(cov=len(judged), tp=tp, fp=fp, fn=fn, tn=tn,
                     p=tp / (tp + fp) * 100, r=tp / (tp + fn) * 100,
                     f1=2 * tp / (2 * tp + fp + fn) * 100)
    return sc


SCORE = scores()


def costs_usd():
    out = {}
    for m in MODELS5:
        pi, po = PRICES[m]
        tot, n = 0.0, 0
        for f in glob.glob(str(ROOT / f"results_main/{m}/wild/*.json")):
            r = json.load(open(f))
            if r.get("state") != "ok" or Path(r["file"]).stem not in COMPILABLE:
                continue
            u = r.get("usage") or {}
            c = r.get("cost_cny")
            if c is None:
                c = (u.get("in", 0) * pi + u.get("out", 0) * po) / 1e6
            tot += c
            n += 1
        out[m] = (tot / n / RATE, n)
    return out


COST = costs_usd()


def fpr_clean():
    out = {}
    for m in MODELS6:
        recs = [json.load(open(f)) for f in glob.glob(str(ROOT / f"results_main/{m}/clean/*.json"))]
        ok = [r for r in recs if r.get("state") == "ok"]
        out[m] = (sum(1 for r in ok if (r.get("verdict") or {}).get("vulnerable")) / len(ok) * 100,
                  len(ok))
    return out


FPR = fpr_clean()


def thinking():
    def load_any(pattern, cats_only=False):
        d = {}
        for f in glob.glob(str(ROOT / pattern), recursive=True):
            r = json.load(open(f))
            if r.get("state") != "ok":
                continue
            p = Path(r["file"])
            if cats_only and p.parent.name not in CATS:
                continue
            d[(p.parent.name, p.stem)] = r
        return d

    abl = {}
    for tag, m, think, pin, pout in (
        ("Kimi", "kimi-k2.6", "kimi-k2.6-thinking-c143", 6.5, 27.0),
        ("Doubao", "doubao-seed-2-1-lite", "doubao-THINKING-c143", 0.8, 2.7),
    ):
        b = load_any(f"results_main/{m}/*/*.json", cats_only=True)
        t = load_any(f"results_main/{think}/*/*.json")
        com = sorted(set(b) & set(t))
        v_b = {k: bool((b[k].get("verdict") or {}).get("vulnerable")) for k in com}
        v_t = {k: bool((t[k].get("verdict") or {}).get("vulnerable")) for k in com}
        flips = [k for k in com if v_b[k] != v_t[k]]
        avg = lambda d, key, sub: sum((d[k].get(key) or {}).get(sub, 0) for k in com) / len(com)
        lat = lambda d: sum(d[k].get("latency_s") or 0 for k in com) / len(com)
        cost = lambda d: (avg(d, "usage", "in") * pin + avg(d, "usage", "out") * pout) / 1e6
        abl[tag] = dict(n=len(com), flips=flips, order=com, verdict_b=v_b, verdict_t=v_t,
                        out_b=avg(b, "usage", "out"),
                        out_t=avg(t, "usage", "out"), lat_b=lat(b), lat_t=lat(t),
                        cost_b=cost(b), cost_t=cost(t))
        abl[tag]["out_x"] = abl[tag]["out_t"] / abl[tag]["out_b"]
        abl[tag]["cost_x"] = abl[tag]["cost_t"] / abl[tag]["cost_b"]
        abl[tag]["lat_x"] = abl[tag]["lat_t"] / abl[tag]["lat_b"]
    return abl


ABL = thinking()
