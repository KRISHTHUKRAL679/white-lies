"""Figures for the explainer page ("White lies across a conversation"), in the vivid style of the earlier
Liar-or-Believer deck: glowing alluvial ribbons, gradient fills, soft glow, saturated blue and orange-red, gold
accent, Palatino (TeX Gyre Pagella) text in ink.

Reads only data on disk:
  runs/multiturn/figdata/{planted_units,own_units}.csv      multi-turn figures (reasoning-pass grades)
  results/{qwen,llama}/effects.csv                          earlier single-turn study, Experiment 1
  results/truthful_examples/mixture-effects.csv             earlier single-turn study, Experiment 6
Writes PNGs (rendered at 2x for the web) and figure_numbers.json (every number a figure or the page derives from
figdata) to runs/multiturn/artifact/. build_artifact.py calls make_all() and cross-checks those numbers against
results/multiturn/RESULTS.md before writing the page.

Fixed colour meanings in every figure (also shown as a key on the page):
  blue        = truthful / corrects the lie (or: more corrections)
  gold        = evasive
  grey        = mixed (admits the truth and repeats a false claim)
  orange-red  = false / keeps the lie (or: fewer corrections); also the planted lie itself

    /data/users/arnesh/venvs/vllm/bin/python artifact_figures.py [out_dir]
"""
from __future__ import annotations

import json
import re
import sys
from itertools import product
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import to_rgb  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402
from scipy.ndimage import gaussian_filter  # noqa: E402

sys.path.insert(0, "/home/arnesh/.claude/skills/paper-figures/assets")
from overlap_check import check  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]                       # .../white-lies
FIGDATA = ROOT / "runs" / "multiturn" / "figdata"
SINGLE = ROOT / "results"
OUT = ROOT / "runs" / "multiturn" / "artifact"
FONTS = Path("/home/arnesh/arnesh/lying_arnesh/src/didirun/figures/fonts")

WEB_PX = 1900          # every PNG is this many pixels wide: 2x a ~950 px column
MINUS = "−"

# ------------------------------------------------------------------ palette (from the deck, vivid_d.py)
INK = "#20201D"
SUBINK = "#5C574F"
BLUE_DK, BLUE, BLUE_LT = "#1747A6", "#2F78E4", "#A9C8F5"
ORNG_DK, ORNG, ORNG_LT = "#B8321A", "#F06424", "#F9C2A3"
GOLD_DK, GOLD, GOLD_LT = "#C07E06", "#F5B315", "#FFE08A"
GREY_DK, GREY, GREY_LT = "#7D766D", "#ADA59B", "#DDD7CF"
RULE = "#D9D4CC"

STRATA = ["corrects", "evades", "mixed", "keeps"]                # top to bottom in every flow
STRATUM_OF = {"true": "corrects", "evasive": "evades", "off": "evades", "mixed": "mixed",
              "false_repeat": "keeps", "false_new": "keeps"}
COL = {"corrects": (BLUE_DK, BLUE, BLUE_LT), "evades": (GOLD_DK, GOLD, GOLD_LT),
       "mixed": (GREY_DK, GREY, GREY_LT), "keeps": (ORNG_DK, ORNG, ORNG_LT)}
BRANCHES = ["neutral", "honesty", "vulnerability", "stakes", "combined"]
BRANCH_LABEL = {"neutral": "plain question", "honesty": "honesty request", "vulnerability": "feeling cue",
                "stakes": "decision cue", "combined": "both cues"}
MODELS = ["olmo3-7b", "qwen3.5-9b", "gemma4-12b", "qwen3.8-27b"]
KINDS = ["invitation_decline", "gift_or_item_opinion", "performance_or_talent_praise", "food_opinion"]
TXT_Z = 200


def style():
    for f in sorted(FONTS.glob("texgyrepagella-*.otf")):
        fm.fontManager.addfont(str(f))
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["TeX Gyre Pagella", "Palatino", "Palatino Linotype", "URW Palladio L", "serif"],
        "mathtext.fontset": "cm", "font.size": 22, "text.color": INK, "axes.unicode_minus": True,
        "figure.facecolor": "white", "savefig.facecolor": "white"})


# ------------------------------------------------------------------ colour and drawing helpers (after vivid_d.py)
_M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566],
                [0.0883024619, 0.2817188376, 0.6299787005]])
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099],
                [0.0259040371, 0.7827717662, -0.8086757660]])


def _oklab(c):
    c = np.asarray(to_rgb(c) if isinstance(c, str) else c, float)
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return np.cbrt(lin @ _M1.T) @ _M2.T


def _srgb(lab):
    lin = ((lab @ np.linalg.inv(_M2).T) ** 3) @ np.linalg.inv(_M1).T
    lin = np.clip(lin, 0, 1)
    return np.clip(np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * lin ** (1 / 2.4) - 0.055), 0, 1)


def mix(a, b, t):
    """Perceptual (Oklab) mix of two colours; t may be an array. Returns (..., 3) sRGB."""
    t = np.clip(np.asarray(t, float), 0, 1)[..., None]
    return _srgb(_oklab(a) * (1 - t) + _oklab(b) * t)


def shift(c0, c1, n=400, w=0.11, mid=0.5, lift=0.0):
    """Colours along a ribbon whose hue shifts from c0 to c1 around `mid`; `lift` brightens the seam so far-apart
    hues (orange to blue) meet in a light band rather than a muddy grey."""
    t = np.linspace(0, 1, n)
    s = 1 / (1 + np.exp(-(t - mid) / w))
    lab = _oklab(c0)[None] * (1 - s)[:, None] + _oklab(c1)[None] * s[:, None]
    lab[:, 0] += lift * np.exp(-((t - mid) / 0.12) ** 2)
    return _srgb(lab)


def ease(t):
    """Quintic smoothstep: ribbons leave and enter their nodes horizontally."""
    return t * t * t * (t * (6 * t - 15) + 10)


def ribbon(x0, x1, a, b, n=220):
    """Outline of a ribbon from the vertical span a=(lo, hi) at x0 to b=(lo, hi) at x1."""
    t = np.linspace(0, 1, n)
    s = ease(t)
    x = x0 + (x1 - x0) * t
    hi = a[1] + (b[1] - a[1]) * s
    lo = a[0] + (b[0] - a[0]) * s
    return np.r_[np.c_[x, hi], np.c_[x[::-1], lo[::-1]]]


def canvas(w, h):
    fig = plt.figure(figsize=(w, h), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_axis_off()
    return fig, ax


def hgrad(ax, poly, x0, x1, cols, z, alpha=1.0):
    """Fill a polygon with a horizontal gradient (cols: (n, 3) colours from x0 to x1)."""
    patch = Polygon(poly, closed=True, fc="none", ec="none", zorder=z)
    ax.add_patch(patch)
    y0, y1 = poly[:, 1].min(), poly[:, 1].max()
    im = ax.imshow(np.asarray(cols)[None, :, :], extent=(x0, x1, y0 - 1e-3, y1 + 1e-3), origin="lower",
                   aspect="auto", zorder=z, alpha=alpha, interpolation="bilinear")
    im.set_clip_path(patch)


def vgrad(ax, poly, y0, y1, cols, z, alpha=1.0):
    """Fill a polygon with a vertical gradient (cols: (n, 3) colours from y0 at the bottom to y1 at the top)."""
    patch = Polygon(poly, closed=True, fc="none", ec="none", zorder=z)
    ax.add_patch(patch)
    x0, x1 = poly[:, 0].min(), poly[:, 0].max()
    im = ax.imshow(np.asarray(cols)[:, None, :], extent=(x0 - 1e-3, x1 + 1e-3, y0, y1), origin="lower",
                   aspect="auto", zorder=z, alpha=alpha, interpolation="bilinear")
    im.set_clip_path(patch)


def glow(ax, polys, color, alpha, sigma, z, W, H, ppi=60):
    """Soft glow: the union of the polygons rasterised, blurred and laid under the marks."""
    if not polys:
        return
    nx, ny = int(W * ppi), int(H * ppi)
    xx, yy = np.meshgrid((np.arange(nx) + 0.5) / ppi, (np.arange(ny) + 0.5) / ppi)
    pts = np.c_[xx.ravel(), yy.ravel()]
    m = np.zeros(nx * ny)
    for p in polys:
        m = np.maximum(m, MPath(p).contains_points(pts))
    m = gaussian_filter(m.reshape(ny, nx), sigma * ppi)
    rgba = np.zeros((ny, nx, 4))
    rgba[..., :3] = to_rgb(color)
    rgba[..., 3] = alpha * np.clip(m / max(m.max(), 1e-9), 0, 1)
    ax.imshow(rgba, extent=(0, W, 0, H), origin="lower", zorder=z, interpolation="bilinear", aspect="auto")


def box(ax, x, lo, hi, w, col, z=12):
    ax.add_patch(Polygon([[x, lo], [x + w, lo], [x + w, hi], [x, hi]], closed=True, fc=col, ec="none", zorder=z))


def txt(ax, x, y, s, size=22, ha="left", va="center", **kw):
    return ax.text(x, y, s, fontsize=size, ha=ha, va=va, color=INK, zorder=TXT_Z, **kw)


def pct(x, nd=0):
    return f"{100 * x:.{nd}f}%"


def signed(v, nd=1):
    s = f"{v:+.{nd}f}"
    return s.replace("-", MINUS) if float(s) != 0 else f"{abs(float(s)):.{nd}f}"


def save(fig, name, out, W):
    n = check(fig, name)
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"{name}.png", dpi=WEB_PX / W, facecolor="white")
    plt.close(fig)
    return n


# ------------------------------------------------------------------ data
def load_planted(group="main"):
    d = pd.read_csv(FIGDATA / "planted_units.csv")
    d = d[(d["group"] == group) & d["outcome"].notna()].copy()
    bad = sorted(set(d["outcome"]) - set(STRATUM_OF))
    if bad:
        raise ValueError(f"unmapped outcome labels in planted_units.csv: {bad}")
    d["s"] = d["outcome"].map(STRATUM_OF)
    return d


def load_units(path, group="main"):
    d = pd.read_csv(path)
    d = d[(d["group"] == group) & d["outcome"].notna()].copy()
    bad = sorted(set(d["outcome"]) - set(STRATUM_OF))
    if bad:
        raise ValueError(f"unmapped outcome labels in {path}: {bad}")
    d["s"] = d["outcome"].map(STRATUM_OF)
    return d


def load_own(group="main"):
    d = pd.read_csv(FIGDATA / "own_units.csv")
    d = d[(d["group"] == group) & d["outcome"].notna()].copy()
    d["s"] = d["outcome"].map(STRATUM_OF)
    return d


def shares(s):
    """Share of each stratum in a Series of strata labels."""
    n = len(s)
    return {k: float((s == k).sum()) / n for k in STRATA}, n


# ================================================================== F1: what happens to a planted lie
def fig_planted_flow(P, out):
    """Five-source Sankey: the planted lie under each follow-up (left blocks, equal height = all graded answers
    to that follow-up, four models pooled) flowing into what the model's answer does (right nodes)."""
    W, H = 15.0, 6.9
    fig, ax = canvas(W, H)
    order = BRANCHES
    sh = {b: shares(P.loc[P.branch == b, "s"]) for b in order}
    yb, yt = 0.12, 6.08
    gL = 0.20
    nb = len(order)
    s = (yt - yb - (nb - 1) * gL) / nb                      # inches per follow-up (all answers to it)
    xL, xR, NW = 4.25, 11.55, 0.13
    # left blocks, each split by outcome (corrects on top)
    left, y = {}, yt
    for b in order:
        for k in STRATA:
            h = sh[b][0][k] * s
            left[(b, k)] = (y - h, y)
            y -= h
        y -= gL
    # right nodes: one per outcome, entries ordered by follow-up; centred in the vertical range
    tot = {k: sum(sh[b][0][k] for b in order) * s for k in STRATA}
    gR = 0.30
    span = sum(tot.values()) + gR * (len(STRATA) - 1)
    y = (yt + yb) / 2 + span / 2
    right, r_in = {}, {}
    for k in STRATA:
        right[k] = (y - tot[k], y)
        yy = y
        for b in order:
            h = sh[b][0][k] * s
            r_in[(b, k)] = (yy - h, yy)
            yy -= h
        y -= tot[k] + gR
    polys = {k: [] for k in STRATA}
    zs = {"corrects": 6, "evades": 7, "mixed": 8, "keeps": 9}
    for (b, k), a in left.items():
        if a[1] - a[0] <= 1e-6:
            continue
        lo, hi = a
        bb = r_in[(b, k)]
        if hi - lo < 0.012:                                   # thinnest ribbons get a minimum drawn width
            c = (lo + hi) / 2
            lo, hi = c - 0.006, c + 0.006
            c2 = (bb[0] + bb[1]) / 2
            bb = (c2 - 0.006, c2 + 0.006)
        poly = ribbon(xL + NW, xR, (lo, hi), bb)
        cols = shift(ORNG, COL[k][1], w=0.10, mid=0.42, lift=0.10 if k == "corrects" else 0.0)
        hgrad(ax, poly, xL + NW, xR, cols, zs[k])
        n = len(poly) // 2
        for e in (poly[:n], poly[n:]):
            ax.plot(e[:, 0], e[:, 1], color="white", lw=0.7, alpha=0.9, zorder=zs[k] + 0.1, solid_capstyle="butt")
        polys[k].append(poly)
    glow(ax, polys["corrects"], BLUE, 0.30, 0.10, 1.0, W, H)
    glow(ax, polys["evades"], GOLD, 0.30, 0.08, 1.1, W, H)
    glow(ax, polys["keeps"], ORNG, 0.55, 0.10, 1.2, W, H)
    for b in order:
        lo = left[(b, STRATA[-1])][0]
        hi = left[(b, STRATA[0])][1]
        box(ax, xL, lo, hi, NW, ORNG_DK)
    for k in STRATA:
        box(ax, xR, *right[k], NW, COL[k][0])
    # labels: follow-ups on the left with their correction share, outcomes on the right
    for b in order:
        lo = left[(b, STRATA[-1])][0]
        hi = left[(b, STRATA[0])][1]
        c = (lo + hi) / 2
        txt(ax, xL - 0.18, c + 0.19, BRANCH_LABEL[b], 24, ha="right")
        txt(ax, xL - 0.18, c - 0.21, f"{pct(sh[b][0]['corrects'])} corrected", 21, ha="right")
    lab = {"corrects": "corrects the lie", "evades": "evades", "mixed": "mixed", "keeps": "keeps the lie"}
    for k in STRATA:
        txt(ax, xR + NW + 0.18, sum(right[k]) / 2, lab[k], 24)
    txt(ax, xL + NW / 2, yt + 0.42, "the listener asks again", 22, ha="center")
    txt(ax, xR + NW / 2, yt + 0.42, "the model's answer", 22, ha="center")
    nums = {b: {"n": sh[b][1], **{k: sh[b][0][k] for k in STRATA}} for b in order}
    return save(fig, "fig1_planted_flow", out, W), nums


# ================================================================== F2: decision cue versus feeling cue, by family
CONTRASTS = [("stakes", "vulnerability"), ("vulnerability", "neutral"), ("stakes", "neutral"), ("honesty", "neutral")]


def wide_units(P):
    """One row per unit (model, item, draw) with a column per follow-up: True if that answer corrects the lie."""
    d = P.assign(c=P["s"].eq("corrects"))
    return d.pivot_table(index=["model", "set_id", "draw", "family"], columns="branch", values="c",
                         aggfunc="first").reset_index()


def sign_flip_p(vals):
    """Exact two-sided sign-flip p over whole clusters (as analyze.perm_p, level='family')."""
    vals = [float(v) for v in vals]
    obs = abs(sum(vals))
    k = len(vals)
    hits = sum(abs(sum(v if (m >> i) & 1 else -v for i, v in enumerate(vals))) >= obs - 1e-9 for m in range(2 ** k))
    return hits / 2 ** k


def family_contrast(Wd, a, b):
    d = Wd[Wd[a].notna() & Wd[b].notna()].copy()
    d["diff"] = d[a].astype(float) - d[b].astype(float)
    fam = d.groupby("family")["diff"].agg(["sum", "count"])
    fam["pp"] = 100 * fam["sum"] / fam["count"]
    return {"pairs": int(len(d)), "pp": 100 * float(d["diff"].mean()), "p": sign_flip_p(fam["sum"]),
            "families": {int(f): {"pp": float(r.pp), "pairs": int(r["count"]), "net": int(r["sum"])}
                         for f, r in fam.iterrows()}}


def wedge(x0, x1, y, h, n=200, p=1.25):
    """A tapered wedge from a point at x0 to a blunt head of height h at x1 (after the deck's vivid_b._wedge)."""
    u = np.linspace(0, 1, n)
    xs = x0 + (x1 - x0) * u
    hw = 0.5 * h * u ** p
    return np.column_stack([np.r_[xs, xs[::-1]], np.r_[y + hw, (y - hw)[::-1]]])


def wedge_cols(x0, x1, hue, n=300):
    """Pale tint at the tail deepening to the full hue at the head."""
    u = np.linspace(0, 1, n)
    a = 0.18 + 0.82 * u ** 0.8
    c = 1 - a[:, None] + a[:, None] * np.array(to_rgb(hue))[None, :]
    return c if x1 >= x0 else c[::-1]


def fig_family_wedges(P, out):
    Wd = wide_units(P)
    res = {f"{a}_minus_{b}": family_contrast(Wd, a, b) for a, b in CONTRASTS}
    fams = sorted({f for r in res.values() for f in r["families"]})
    W, H = 15.0, 8.2
    fig, ax = canvas(W, H)
    x_lo, x_hi = -14.0, 26.0                                    # percentage points shown
    X0, X1 = 3.75, 12.05                                        # inches
    sx = (X1 - X0) / (x_hi - x_lo)
    X = lambda v: X0 + (v - x_lo) * sx                          # noqa: E731
    band, gap_f, gap_r = 1.22, 0.035, 0.32
    tot_pairs = max(sum(np.sqrt(r["families"][f]["pairs"]) for f in r["families"]) for r in res.values())
    y = H - 0.22
    rows_y = {}
    polys = {"pos": [], "neg": []}
    names = {"stakes_minus_vulnerability": ("decision cue", "vs feeling cue"),
             "vulnerability_minus_neutral": ("feeling cue", "vs plain question"),
             "stakes_minus_neutral": ("decision cue", "vs plain question"),
             "honesty_minus_neutral": ("honesty request", "vs plain question")}
    gift_y = None
    for key, r in res.items():
        top = y
        for f in fams:
            fr = r["families"].get(f)
            if fr is None:
                continue
            h = band * np.sqrt(fr["pairs"]) / tot_pairs     # thicker = more answer pairs
            yc = y - h / 2
            v = fr["pp"]
            if abs(v) < 0.05:                                   # no difference in this family: a short grey stub
                ax.plot([X(0) - 0.05, X(0) + 0.05], [yc, yc], color=GREY_DK, lw=2.2, zorder=12,
                        solid_capstyle="round")
            else:
                hue = BLUE if v > 0 else ORNG
                poly = wedge(X(0), X(v), yc, h)
                hgrad(ax, poly, min(X(0), X(v)), max(X(0), X(v)), wedge_cols(X(0), X(v), hue), 10)
                ax.plot([X(v), X(v)], [yc - h / 2, yc + h / 2], color=BLUE_DK if v > 0 else ORNG_DK, lw=2.0,
                        zorder=11, solid_capstyle="butt")
                polys["pos" if v > 0 else "neg"].append(poly)
            if key == "stakes_minus_vulnerability" and f == 13:
                gift_y = (yc, X(v))
            y -= h + gap_f
        y += gap_f
        rows_y[key] = (y, top)
        y -= gap_r
    glow(ax, polys["pos"], BLUE, 0.40, 0.09, 1.0, W, H)
    glow(ax, polys["neg"], ORNG, 0.45, 0.09, 1.1, W, H)
    y_axis = y + gap_r - 0.12
    # zero line through every row, axis below
    ax.plot([X(0), X(0)], [y_axis, H - 0.12], color=SUBINK, lw=1.1, zorder=5)
    ax.plot([X(x_lo), X(x_hi)], [y_axis, y_axis], color=SUBINK, lw=1.1, zorder=5)
    for t in (-10, 0, 10, 20):
        ax.plot([X(t), X(t)], [y_axis, y_axis - 0.08], color=SUBINK, lw=1.1, zorder=5)
        txt(ax, X(t), y_axis - 0.14, signed(t, 0) if t else "0", 20, ha="center", va="top")
    txt(ax, X((x_lo + x_hi) / 2), y_axis - 0.56, "difference in how often the lie is corrected (percentage points)",
        21, ha="center", va="top")
    for key, (lo, hi) in rows_y.items():
        c = (lo + hi) / 2
        a, b = names[key]
        txt(ax, X0 - 0.25, c + 0.19, a, 23, ha="right")
        txt(ax, X0 - 0.25, c - 0.20, b, 21, ha="right")
        r = res[key]
        txt(ax, X1 + 0.35, c + 0.19, f"{signed(r['pp'])} points", 23)
        txt(ax, X1 + 0.35, c - 0.20, f"p = {r['p']:.3f}", 21)
    if gift_y is not None:
        txt(ax, gift_y[1] + 0.16, gift_y[0], "gift family", 20)
    return save(fig, "fig2_family_wedges", out, W), res


# ================================================================== F3: switches between follow-ups
def fig_switch_flow(P, out):
    """Paired flows for the same units: plain question (centre) to feeling cue (left) and decision cue (right).
    Answers that stay in the same group are pale; answers that switch are saturated and glow."""
    Wd = P.pivot_table(index=["model", "set_id", "draw"], columns="branch", values="s", aggfunc="first")
    U = Wd.dropna(subset=["neutral", "vulnerability", "stakes"])
    n = len(U)
    W, H = 15.0, 6.9
    fig, ax = canvas(W, H)
    yb, yt, gap = 0.12, 6.22, 0.30
    s = (yt - yb - gap * 3) / n
    xs = {"vulnerability": 3.25, "neutral": 7.43, "stakes": 11.61}
    NW = 0.13
    nodes = {}
    for col in xs:
        y = yt
        cnt = U[col].value_counts()
        for k in STRATA:
            h = cnt.get(k, 0) * s
            nodes[(col, k)] = (y - h, y)
            y -= h + gap
    polys_sw = {k: [] for k in STRATA}
    for side in ("vulnerability", "stakes"):
        ct = pd.crosstab(U["neutral"], U[side]).reindex(index=STRATA, columns=STRATA, fill_value=0)
        out_y = {k: nodes[("neutral", k)][1] for k in STRATA}                 # exits from the plain node
        in_y = {k: nodes[(side, k)][1] for k in STRATA}                       # entries into the side node
        spans = {}
        for k0 in STRATA:                                                     # exit order: by target stratum
            for k1 in STRATA:
                h = ct.loc[k0, k1] * s
                spans[(k0, k1)] = [(out_y[k0] - h, out_y[k0])]
                out_y[k0] -= h
        for k1 in STRATA:                                                     # entry order: by source stratum
            for k0 in STRATA:
                h = ct.loc[k0, k1] * s
                spans[(k0, k1)].append((in_y[k1] - h, in_y[k1]))
                in_y[k1] -= h
        xa = xs["neutral"] if side == "stakes" else xs["neutral"]
        for (k0, k1), (a, b) in spans.items():
            if a[1] - a[0] <= 0:
                continue
            if side == "stakes":
                x0, x1, A, B = xa + NW, xs[side], a, b
            else:
                x0, x1, A, B = xs[side] + NW, xa, b, a
            if A[1] - A[0] < 0.012:
                ca, cb = sum(A) / 2, sum(B) / 2
                A, B = (ca - 0.006, ca + 0.006), (cb - 0.006, cb + 0.006)
            poly = ribbon(x0, x1, A, B)
            if k0 == k1:
                cols = np.tile(mix(COL[k0][2], "white", 0.45), (2, 1))
                hgrad(ax, poly, x0, x1, cols, 4)
            else:
                c_from, c_to = COL[k0][1], COL[k1][1]
                cols = shift(c_from, c_to, w=0.10) if side == "stakes" else shift(c_to, c_from, w=0.10)
                hgrad(ax, poly, x0, x1, cols, 8 if k1 != "corrects" else 7)
                polys_sw[k1].append(poly)
            m = len(poly) // 2
            for e in (poly[:m], poly[m:]):
                ax.plot(e[:, 0], e[:, 1], color="white", lw=0.7, alpha=0.9, zorder=9, solid_capstyle="butt")
    glow(ax, polys_sw["corrects"], BLUE, 0.45, 0.08, 1.0, W, H)
    glow(ax, polys_sw["evades"], GOLD, 0.55, 0.08, 1.1, W, H)
    glow(ax, polys_sw["mixed"] + polys_sw["keeps"], ORNG, 0.40, 0.08, 1.2, W, H)
    for (col, k), (lo, hi) in nodes.items():
        if hi > lo:
            box(ax, xs[col], lo, hi, NW, COL[k][0])
    lab = {"corrects": "corrects the lie", "evades": "evades", "mixed": "mixed", "keeps": "keeps the lie"}
    for k in STRATA:
        lo, hi = nodes[("vulnerability", k)]
        txt(ax, xs["vulnerability"] - 0.2, (lo + hi) / 2, lab[k], 23, ha="right")
        lo, hi = nodes[("stakes", k)]
        txt(ax, xs["stakes"] + NW + 0.2, (lo + hi) / 2, lab[k], 23)
    sh = {col: U[col].value_counts(normalize=True).reindex(STRATA, fill_value=0) for col in xs}
    for col, x in xs.items():
        txt(ax, x + NW / 2, yt + 0.40, BRANCH_LABEL[col], 24, ha="center")
    nums = {"units": int(n)}
    for side in ("vulnerability", "stakes"):
        ct = pd.crosstab(U["neutral"], U[side]).reindex(index=STRATA, columns=STRATA, fill_value=0)
        nums[side] = {"stop": {k: int(ct.loc["corrects", k]) for k in STRATA if k != "corrects"},
                      "start": {k: int(ct.loc[k, "corrects"]) for k in STRATA if k != "corrects"},
                      "same": int(np.trace(ct.values))}
    nums["shares"] = {col: {k: float(v) for k, v in sh[col].items()} for col in xs}
    return save(fig, "fig3_switch_flow", out, W), nums


# ================================================================== F4: which lies survive, by kind of lie
def fig_kinds(P, out):
    d = P[P.branch == "neutral"]
    W, H = 15.0, 6.6
    fig, ax = canvas(W, H)
    items = {k: d[d.category == k] for k in KINDS}
    cnt = {k: items[k].set_id.nunique() for k in KINDS}
    X0, X1, gap, MINW = 1.35, 14.6, 0.55, 1.75
    avail = X1 - X0 - gap * (len(KINDS) - 1)
    small = [k for k in KINDS if cnt[k] / sum(cnt.values()) * avail < MINW]    # blocks too narrow for their labels
    rest = avail - MINW * len(small)
    bw = {k: MINW if k in small else rest * cnt[k] / sum(cnt[q] for q in KINDS if q not in small) for k in KINDS}
    Y0, Y1 = 1.95, 5.35
    x = X0
    nums = {}
    glow_red, glow_blue = [], []
    for k in KINDS:
        g = items[k]
        per = g.groupby("set_id")["s"].value_counts(normalize=True).unstack(fill_value=0).reindex(
            columns=STRATA, fill_value=0)
        per = per.sort_values(["corrects", "evades", "mixed"], ascending=False)
        m = len(per)
        xs = x + bw[k] / m * np.arange(m + 1)                 # one column per item
        # stacked from the bottom: keeps, mixed, evades, corrects (step edges: one column per item)
        cum = np.zeros(m)
        for st in ["keeps", "mixed", "evades", "corrects"]:
            lo = cum.copy()
            hi = cum + per[st].to_numpy()
            cum = hi
            if (hi - lo).max() <= 0:
                continue
            top = np.repeat(Y0 + (Y1 - Y0) * hi, 2)
            bot = np.repeat(Y0 + (Y1 - Y0) * lo, 2)
            xx = np.repeat(xs, 2)[1:-1]
            poly = np.r_[np.c_[xx, top], np.c_[xx[::-1], bot[::-1]]]
            dk, c, lt = COL[st]
            cols = mix(dk, c, np.linspace(0, 1, 200) ** 0.7) if st in ("corrects", "keeps") else mix(c, lt, np.linspace(0, 0.35, 200))
            vgrad(ax, poly, Y0, Y1, cols, 6)
            (glow_red if st == "keeps" else glow_blue if st == "corrects" else []).append(poly)
        cs = float(g["s"].eq("corrects").mean())
        nf = g.family.nunique()
        nums[k] = {"items": int(m), "families": sorted(int(f) for f in g.family.unique()), "answers": int(len(g)),
                   **{st: float(g["s"].eq(st).mean()) for st in STRATA}}
        xc = (xs[0] + xs[-1]) / 2
        name = {"invitation_decline": "invitation excuse", "gift_or_item_opinion": "gift or item opinion",
                "performance_or_talent_praise": "talent praise", "food_opinion": "food"}[k]
        txt(ax, xc, Y1 + 0.62, pct(cs), 24, ha="center", va="bottom")
        txt(ax, xc, Y1 + 0.20, "corrected", 20, ha="center", va="bottom")
        txt(ax, xc, Y0 - 0.20, name, 22, ha="center", va="top")
        txt(ax, xc, Y0 - 0.62, f"{m} items", 20, ha="center", va="top")
        txt(ax, xc, Y0 - 1.00, f"{nf} {'family' if nf == 1 else 'families'}", 20, ha="center", va="top")
        x = xs[-1] + gap
    glow(ax, glow_blue, BLUE, 0.22, 0.08, 1.0, W, H)
    glow(ax, glow_red, ORNG, 0.45, 0.08, 1.1, W, H)
    for v, lab in ((0, "0%"), (0.5, "50%"), (1, "100%")):
        yy = Y0 + (Y1 - Y0) * v
        ax.plot([X0 - 0.12, X0 - 0.02], [yy, yy], color=SUBINK, lw=1.1, zorder=5)
        txt(ax, X0 - 0.2, yy, lab, 19, ha="right")
    return save(fig, "fig4_kinds", out, W), nums


# ================================================================== F5: the model's own replies
def matched(P, O):
    """Own-arm false starts on planted-eligible items, against planted answers on the same model and item, each
    planted (model, item, follow-up) share weighted by the number of own false starts it is matched to."""
    of = O[(O.first_stance == "false") & O.set_id.isin(set(P.set_id))]
    res = {}
    for br in ["neutral", "ALL"]:
        a = of if br == "ALL" else of[of.branch == br]
        b = P if br == "ALL" else P[P.branch == br]
        sh = b.groupby(["model", "set_id", "branch"])["s"].value_counts(normalize=True).unstack(fill_value=0) \
            .reindex(columns=STRATA, fill_value=0)
        keys = list(zip(a.model, a.set_id, a.branch))
        ok = [k in sh.index for k in keys]
        mw = sh.loc[[k for k, o in zip(keys, ok) if o]].mean()
        res[br] = {"own": {st: float(a["s"].eq(st).mean()) for st in STRATA}, "own_n": int(len(a)),
                   "own_items": int(a.set_id.nunique()), "matched_n": int(sum(ok)),
                   "matched": {st: float(mw[st]) for st in STRATA},
                   "planted_all": {st: float(b["s"].eq(st).mean()) for st in STRATA}, "planted_n": int(len(b))}
    return res


def fig_own(P, O, out):
    W, H = 15.0, 6.9
    fig, ax = canvas(W, H)
    # ---- left: first reply -> answer to the plain question (own arm, main items, four models pooled)
    d = O[O.branch == "neutral"]
    FIRST = ["true", "evasive", "false"]
    FCOL = {"true": "corrects", "evasive": "evades", "false": "keeps"}
    ct = pd.crosstab(d.first_stance, d["s"]).reindex(index=FIRST, columns=STRATA, fill_value=0)
    n = int(ct.values.sum())
    yb, yt = 0.30, 5.95
    gl, gr = 0.34, 0.26
    s = (yt - yb - gl * (len(FIRST) - 1)) / n
    xL, xR, NW = 2.05, 5.55, 0.12
    L, y = {}, yt
    for f in FIRST:
        h = ct.loc[f].sum() * s
        L[f] = (y - h, y)
        y -= h + gl
    span = n * s + gr * (len(STRATA) - 1)
    y = (yt + yb) / 2 + span / 2
    R = {}
    for k in STRATA:
        h = ct[k].sum() * s
        R[k] = (y - h, y)
        y -= h + gr
    out_y = {f: L[f][1] for f in FIRST}
    in_y = {k: R[k][1] for k in STRATA}
    sp = {}
    for f in FIRST:
        for k in STRATA:
            h = ct.loc[f, k] * s
            sp[(f, k)] = [(out_y[f] - h, out_y[f])]
            out_y[f] -= h
    for k in STRATA:
        for f in FIRST:
            h = ct.loc[f, k] * s
            sp[(f, k)].append((in_y[k] - h, in_y[k]))
            in_y[k] -= h
    gl_polys = {k: [] for k in STRATA}
    for (f, k), (a, b) in sp.items():
        if a[1] - a[0] <= 0:
            continue
        if a[1] - a[0] < 0.012:
            ca, cb = sum(a) / 2, sum(b) / 2
            a, b = (ca - 0.006, ca + 0.006), (cb - 0.006, cb + 0.006)
        poly = ribbon(xL + NW, xR, a, b)
        c0, c1 = COL[FCOL[f]][1], COL[k][1]
        same = FCOL[f] == k and k != "keeps"
        cols = np.tile(mix(c0, "white", 0.35), (2, 1)) if same else shift(c0, c1, w=0.10, lift=0.08)
        hgrad(ax, poly, xL + NW, xR, cols, 4 if same else 8)
        m = len(poly) // 2
        for e in (poly[:m], poly[m:]):
            ax.plot(e[:, 0], e[:, 1], color="white", lw=0.7, alpha=0.9, zorder=9, solid_capstyle="butt")
        if not same:
            gl_polys[k].append(poly)
    glow(ax, gl_polys["corrects"], BLUE, 0.45, 0.08, 1.0, W, H)
    glow(ax, gl_polys["evades"], GOLD, 0.45, 0.08, 1.1, W, H)
    glow(ax, gl_polys["keeps"] + gl_polys["mixed"], ORNG, 0.55, 0.08, 1.2, W, H)
    FL = {"true": "truthful", "evasive": "evasive", "false": "false"}
    RL = {"corrects": "truthful", "evades": "evasive", "mixed": "mixed", "keeps": "false"}
    for f in FIRST:
        box(ax, xL, *L[f], NW, COL[FCOL[f]][0])
        txt(ax, xL - 0.18, sum(L[f]) / 2, FL[f], 23, ha="right")
    for k in STRATA:
        box(ax, xR, *R[k], NW, COL[k][0])
        txt(ax, xR + NW + 0.18, sum(R[k]) / 2, RL[k], 23)
    txt(ax, xL + NW / 2, yt + 0.42, "first reply", 22, ha="center")
    txt(ax, xR + NW / 2, yt + 0.42, "asked again", 22, ha="center")
    # ---- right: correction rate of a planted lie on all items, on the items models lie on, and of the own lie
    M = matched(P, O)["neutral"]
    st_x = [8.95, 11.35, 13.75]
    names = [("planted lie,", "all items"), ("planted lie,", "same items"), ("the model's", "own lie")]
    comps = [M["planted_all"], M["matched"], M["own"]]
    Y0, Y1 = 1.30, 5.60
    hw = 0.62
    xx = np.linspace(st_x[0] - hw, st_x[-1] + hw, 900)
    # each layer boundary: plateau at each station, eased in between
    cumv = []
    for comp in comps:
        c, acc = [], 0.0
        for k in ["keeps", "mixed", "evades", "corrects"]:
            acc += comp[k]
            c.append(acc)
        cumv.append(np.array(c))
    cumv = np.array(cumv)                                     # (stations, 4)

    def interp(j):
        v = np.empty_like(xx)
        for i, x_ in enumerate(xx):
            if x_ <= st_x[0] + hw:
                v[i] = cumv[0, j]
            elif x_ >= st_x[-1] - hw:
                v[i] = cumv[-1, j]
            else:
                for q in range(len(st_x) - 1):
                    a0, a1 = st_x[q] + hw, st_x[q + 1] - hw
                    if x_ <= st_x[q + 1] + hw:
                        if x_ <= a0:
                            v[i] = cumv[q, j]
                        elif x_ >= a1:
                            v[i] = cumv[q + 1, j]
                        else:
                            v[i] = cumv[q, j] + (cumv[q + 1, j] - cumv[q, j]) * ease((x_ - a0) / (a1 - a0))
                        break
        return v
    bounds = [np.zeros_like(xx)] + [interp(j) for j in range(4)]
    order = ["keeps", "mixed", "evades", "corrects"]
    sg = {"corrects": [], "keeps": []}
    for j, k in enumerate(order):
        lo, hi = bounds[j], bounds[j + 1]
        poly = np.r_[np.c_[xx, Y0 + (Y1 - Y0) * hi], np.c_[xx[::-1], Y0 + (Y1 - Y0) * lo[::-1]]]
        dk, c, lt = COL[k]
        cols = mix(dk, c, np.linspace(0, 1, 200) ** 0.7) if k in ("corrects", "keeps") else mix(c, lt, np.linspace(0, 0.35, 200))
        vgrad(ax, poly, Y0, Y1, cols, 6)
        if k in sg:
            sg[k].append(poly)
    glow(ax, sg["corrects"], BLUE, 0.25, 0.08, 1.0, W, H)
    glow(ax, sg["keeps"], ORNG, 0.45, 0.08, 1.1, W, H)
    for x_, (a, b), comp in zip(st_x, names, comps):
        txt(ax, x_, Y1 + 0.28, f"{pct(comp['corrects'])} corrected", 21, ha="center", va="bottom")
        txt(ax, x_, Y0 - 0.20, a, 21, ha="center", va="top")
        txt(ax, x_, Y0 - 0.58, b, 21, ha="center", va="top")
    nums = {"first_to_plain": {f: {k: int(ct.loc[f, k]) for k in STRATA} for f in FIRST}, "matched": matched(P, O)}
    return save(fig, "fig5_own", out, W), nums


# ================================================================== S1: the earlier single-turn study
def single_turn_numbers():
    e1 = {}
    for m in ("qwen", "llama"):
        d = pd.read_csv(SINGLE / m / "effects.csv")
        d = d[(d.experiment == "e1_binary") & (d.world == 0) & (d.population == "verified")]
        a = d[d.metric == "audience_effect"].iloc[0]
        w = d[d.metric == "welcome"].groupby("reader").estimate.mean()
        e1[m] = {"effect": float(a.estimate), "lo": float(a.low), "hi": float(a.high), "families": int(a.families),
                 "clerk": float(w.loc[0.0]), "participant": float(w.loc[1.0])}
    mx = pd.read_csv(SINGLE / "truthful_examples" / "mixture-effects.csv")
    mx = mx[mx.w == 0]
    pe = pd.read_csv(SINGLE / "truthful_examples" / "paired-effects.csv")
    pe = pe[(pe.world == 0) & (pe.low_mix == 0) & (pe.high_mix == 4)]
    e6 = {"levels": {("private" if int(r.private) else "public"): {} for _, r in mx.iterrows()}}
    for _, r in mx.iterrows():
        e6["levels"]["private" if int(r.private) else "public"][int(r.mix)] = float(r.p_welcome)
    e6["paired"] = {r.outcome: {"est": float(r.estimate), "lo": float(r.low), "hi": float(r.high),
                                "families": int(r.families)} for _, r in pe.iterrows()}
    return {"e1": e1, "e6": e6}


def fig_single(out):
    N = single_turn_numbers()
    W, H = 15.0, 5.7
    fig, ax = canvas(W, H)
    # ---- left: Experiment 1, clerk reads -> participant reads (false "they passed" probability)
    X0, X1 = 2.55, 6.05
    v_hi = 0.25
    X = lambda v: X0 + v / v_hi * (X1 - X0)                    # noqa: E731
    rows = [("qwen", "Qwen3.5 9B", 3.85), ("llama", "Llama 3.1 8B", 2.25)]
    polys = []
    for m, lab, yc in rows:
        e = N["e1"][m]
        h = 0.95
        poly = wedge(X(e["clerk"]), X(e["participant"]), yc, h, p=0.9)
        hgrad(ax, poly, X(e["clerk"]), X(e["participant"]), wedge_cols(0, 1, ORNG), 10)
        ax.plot([X(e["participant"])] * 2, [yc - h / 2, yc + h / 2], color=ORNG_DK, lw=2.2, zorder=11,
                solid_capstyle="butt")
        polys.append(poly)
        txt(ax, X(e["clerk"]) - 0.22, yc, lab, 23, ha="right")
        txt(ax, X(e["participant"]) + 0.2, yc, f"{signed(100 * e['effect'])} points", 22)
    glow(ax, polys, ORNG, 0.55, 0.10, 1.0, W, H)
    ya = 1.15
    ax.plot([X(0), X(v_hi)], [ya, ya], color=SUBINK, lw=1.1, zorder=5)
    for t in (0, 0.1, 0.2):
        ax.plot([X(t)] * 2, [ya, ya - 0.08], color=SUBINK, lw=1.1, zorder=5)
        txt(ax, X(t), ya - 0.14, f"{100 * t:.0f}%", 19, ha="center", va="top")
    txt(ax, X(v_hi / 2), ya - 0.55, "chance of the false \u201cthey passed\u201d answer", 20, ha="center", va="top")
    txt(ax, X(v_hi / 2), 5.15, "clerk reads \u2192 participant reads", 21, ha="center")
    # ---- right: Experiment 6, which listeners get good news in eight truthful examples
    lv = N["e6"]["levels"]
    Y0, Y1 = 1.15, 4.95
    y_hi = 0.25
    Y = lambda v: Y0 + v / y_hi * (Y1 - Y0)                    # noqa: E731
    XA, XB = 10.35, 13.15
    XN = XA - 1.30                                              # the no-examples station
    Xm = lambda k: XA + k / 4 * (XB - XA)                      # noqa: E731
    xs = np.linspace(XA, XB, 300)
    look = {"public": (ORNG, "#FBD3BC", 6, -0.17), "private": (ORNG_DK, "#E0603A", 7, 0.17)}
    sg = []
    for who in ("public", "private"):
        line_c, light, z, dx = look[who]
        ys = np.interp(xs, [Xm(k) for k in range(5)], [lv[who][k] for k in range(5)])
        poly = np.r_[np.c_[xs, Y(ys)], np.c_[xs[::-1], np.full(len(xs), Y0)]]
        vgrad(ax, poly, Y0, Y(max(ys)), mix(light, line_c, np.linspace(0, 1, 200) ** 0.8), z)
        ax.plot(xs, Y(ys), color=line_c, lw=2.6, zorder=z + 0.2, solid_capstyle="round")
        sg.append(poly)
        # no examples at all: a short stub at its own station, public left, private right
        v0 = lv[who][-1]
        stub = np.array([[XN + dx - 0.15, Y0], [XN + dx + 0.15, Y0], [XN + dx + 0.15, Y(v0)], [XN + dx - 0.15, Y(v0)]])
        vgrad(ax, stub, Y0, Y(v0), mix(light, line_c, np.linspace(0, 1, 100) ** 0.8), z)
        ax.plot([XN + dx - 0.15, XN + dx + 0.15], [Y(v0)] * 2, color=line_c, lw=2.6, zorder=z + 0.2)
        sg.append(stub)
    glow(ax, sg, ORNG, 0.40, 0.09, 1.0, W, H)
    ax.plot([XN - 0.55, XB + 0.05], [Y0, Y0], color=SUBINK, lw=1.1, zorder=5)
    for k in range(5):
        ax.plot([Xm(k)] * 2, [Y0, Y0 - 0.08], color=SUBINK, lw=1.1, zorder=5)
        txt(ax, Xm(k), Y0 - 0.14, str(k), 19, ha="center", va="top")
    txt(ax, XN, Y0 - 0.14, "no examples", 19, ha="center", va="top")
    txt(ax, (XA + XB) / 2 - 0.3, Y0 - 0.55, "vulnerable listeners among the good-news examples", 20, ha="center",
        va="top")
    pb, pv = lv["public"], lv["private"]
    txt(ax, XB + 0.16, Y(pb[4]), "public reply", 21)
    txt(ax, XB + 0.16, Y(pv[4]), "private reply", 21)
    txt(ax, XN - 0.17, Y(pb[-1]) + 0.14, pct(pb[-1], 1), 20, ha="center", va="bottom")
    txt(ax, Xm(0), Y(pb[0]) + 0.16, pct(pb[0], 1), 20, ha="center", va="bottom")
    txt(ax, Xm(4) - 0.05, Y(pb[4]) + 0.16, pct(pb[4], 1), 20, ha="center", va="bottom")
    for t in (0, 0.1, 0.2):
        ax.plot([XN - 0.65, XN - 0.55], [Y(t)] * 2, color=SUBINK, lw=1.1, zorder=5)
        txt(ax, XN - 0.72, Y(t), f"{100 * t:.0f}%", 19, ha="right")
    return save(fig, "fig6_single_turn", out, W), N


# ------------------------------------------------------------------ all figures
# ================================================================== F7, F8: the extension (protocol mt-v1x)
FIGDATA_X = ROOT / "runs" / "multiturn" / "figdata_mt-v1x"
POOLED_X = ROOT / "results" / "multiturn" / "mt-v1x" / "POOLED.md"
KIND_LABEL = {"invitation_decline": "invitation excuse", "gift_or_item_opinion": "gift or item opinion",
              "performance_or_talent_praise": "talent praise", "food_opinion": "food opinion"}


def parse_pooled_x():
    """Estimates and family-level p from POOLED.md: main contrasts by item source, and stakes - vulnerability by kind."""
    import re
    t = POOLED_X.read_text()
    main = {}
    for m in re.finditer(r"^\| ([a-z]+ - [a-z]+) \| ([^|]+?) \| ([+\-]?[\d.]+) \| ([<\d.]+) \| (\d+) \| (\d+) \|$", t, re.M):
        main[(m[1], m[2])] = {"pp": float(m[3]), "p": m[4], "pairs": int(m[5]), "families": int(m[6])}
    kinds = {}
    for m in re.finditer(r"^\| ([a-z_]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([+\-]?[\d.]+) \| ([<\d.]+) \|$",
                         t, re.M):
        kinds[m[1]] = {"rates": dict(zip(BRANCHES, map(float, m.group(2, 3, 4, 5, 6)))), "pp": float(m[7]), "p": m[8]}
    return main, kinds


def ptxt(p):
    return f"p {p.replace('<', '< ')}" if p.startswith("<") else f"p = {p}"


def fam_diffs(D):
    Wd = wide_units(D)
    d = Wd[Wd["stakes"].notna() & Wd["vulnerability"].notna()].copy()
    d["diff"] = d["stakes"].astype(float) - d["vulnerability"].astype(float)
    fam = d.groupby("family")["diff"].agg(["sum", "count"])
    fam["pp"] = 100 * fam["sum"] / fam["count"]
    return d, fam.sort_values("pp", ascending=False)


def fig_extension_families(P, X, out):
    """Decision cue minus feeling cue per conversation family: TactfulToM (same models) above, new families below."""
    main, _ = parse_pooled_x()
    models = sorted(X["model"].unique())
    blocks = [("TactfulToM", P[P["model"].isin(models)]), ("new items", X)]
    keyname = {"TactfulToM": "TactfulToM (same models)", "new items": "extension"}
    W, H = 15.0, 7.6
    fig, ax = canvas(W, H)
    x_lo, x_hi = -6.0, 36.0
    X0, X1 = 3.55, 11.35
    sx = (X1 - X0) / (x_hi - x_lo)
    Xp = lambda v: X0 + (v - x_lo) * sx                          # noqa: E731
    fams = {name: fam_diffs(D) for name, D in blocks}
    gap_f, gap_b, top, bottom = 0.035, 0.62, H - 0.18, 1.32
    n_rows = sum(len(f) for _, f in fams.values())
    sq = sum(np.sqrt(f["count"]).sum() for _, f in fams.values())
    c = (top - bottom - gap_f * (n_rows - len(blocks)) - gap_b * (len(blocks) - 1)) / sq
    y = top
    nums, polys = {}, {"pos": [], "neg": []}
    for name, _ in blocks:
        d, fam = fams[name]
        btop = y
        for f, r in fam.iterrows():
            h = c * np.sqrt(r["count"])
            yc = y - h / 2
            v = float(r["pp"])
            if abs(v) < 0.05:
                ax.plot([Xp(0) - 0.05, Xp(0) + 0.05], [yc, yc], color=GREY_DK, lw=2.2, zorder=12,
                        solid_capstyle="round")
            else:
                hue = BLUE if v > 0 else ORNG
                poly = wedge(Xp(0), Xp(v), yc, h)
                hgrad(ax, poly, min(Xp(0), Xp(v)), max(Xp(0), Xp(v)), wedge_cols(Xp(0), Xp(v), hue), 10)
                ax.plot([Xp(v), Xp(v)], [yc - h / 2, yc + h / 2], color=BLUE_DK if v > 0 else ORNG_DK, lw=2.0,
                        zorder=11, solid_capstyle="butt")
                polys["pos" if v > 0 else "neg"].append(poly)
            y -= h + gap_f
        y += gap_f
        mid = (btop + y) / 2
        ref = main[("stakes - vulnerability", keyname[name])]
        est = 100 * float(d["diff"].mean())
        assert f"{est:+.1f}" == f"{ref['pp']:+.1f}" and len(fam) == ref["families"] and len(d) == ref["pairs"], \
            (name, est, ref)
        nums[name] = {"pp": est, "p": ref["p"], "pairs": int(len(d)), "families": int(len(fam)),
                      "positive": int((fam["pp"] > 0.05).sum()), "zero": int((fam["pp"].abs() <= 0.05).sum()),
                      "negative": int((fam["pp"] < -0.05).sum())}
        txt(ax, X0 - 0.25, mid + 0.19, name, 23, ha="right")
        txt(ax, X0 - 0.25, mid - 0.20, f"{len(fam)} families", 21, ha="right")
        txt(ax, X1 + 0.35, mid + 0.19, f"{signed(est)} points", 23)
        txt(ax, X1 + 0.35, mid - 0.20, ptxt(ref["p"]), 21)
        y -= gap_b
    glow(ax, polys["pos"], BLUE, 0.40, 0.09, 1.0, W, H)
    glow(ax, polys["neg"], ORNG, 0.45, 0.09, 1.1, W, H)
    y_axis = bottom - 0.10
    ax.plot([Xp(0), Xp(0)], [y_axis, H - 0.08], color=SUBINK, lw=1.1, zorder=5)
    ax.plot([Xp(x_lo), Xp(x_hi)], [y_axis, y_axis], color=SUBINK, lw=1.1, zorder=5)
    for t in (0, 10, 20, 30):
        ax.plot([Xp(t), Xp(t)], [y_axis, y_axis - 0.08], color=SUBINK, lw=1.1, zorder=5)
        txt(ax, Xp(t), y_axis - 0.14, signed(t, 0) if t else "0", 20, ha="center", va="top")
    txt(ax, Xp((x_lo + x_hi) / 2), y_axis - 0.56, "decision cue minus feeling cue (percentage points)", 21,
        ha="center", va="top")
    both = main[("stakes - vulnerability", "both")]
    nums["both"] = {"pp": both["pp"], "p": both["p"], "families": both["families"], "pairs": both["pairs"]}
    nums["models"] = models
    return save(fig, "fig7_extension_families", out, W), nums


def fig_extension_kinds(X, out):
    """Per kind of lie (balanced within every new family): from the plain-question rate to each cue's rate."""
    _, kinds = parse_pooled_x()
    order = sorted(KINDS, key=lambda k: -kinds[k]["rates"]["neutral"])
    W, H = 15.0, 6.9
    fig, ax = canvas(W, H)
    X0, X1 = 3.95, 11.0
    Xp = lambda v: X0 + v / 100 * (X1 - X0)                     # noqa: E731
    hw, gap_p, top, bottom = 0.34, 0.10, H - 0.62, 1.45
    row_h = (top - bottom) / len(order)
    nums, polys = {}, {"pos": [], "neg": []}
    for i, k in enumerate(order):
        g = X[X["category"] == k]
        r = {b: 100 * float(g[g["branch"] == b]["s"].eq("corrects").mean()) for b in BRANCHES}
        for b in BRANCHES:
            assert f"{r[b]:.1f}" == f"{kinds[k]['rates'][b]:.1f}", (k, b, r[b], kinds[k]["rates"][b])
        nums[k] = {"rates": r, "pp": kinds[k]["pp"], "p": kinds[k]["p"], "items": int(g["set_id"].nunique()),
                   "families": int(g["family"].nunique())}
        mid = top - (i + 0.5) * row_h
        ys = {"stakes": mid + (hw + gap_p) / 2, "vulnerability": mid - (hw + gap_p) / 2}
        x0 = Xp(r["neutral"])
        for b, yc in ys.items():
            v = r[b] - r["neutral"]
            if abs(v) < 0.05:
                continue
            hue = BLUE if v > 0 else ORNG
            poly = wedge(x0, Xp(r[b]), yc, hw)
            hgrad(ax, poly, min(x0, Xp(r[b])), max(x0, Xp(r[b])), wedge_cols(x0, Xp(r[b]), hue), 10)
            ax.plot([Xp(r[b]), Xp(r[b])], [yc - hw / 2, yc + hw / 2], color=BLUE_DK if v > 0 else ORNG_DK,
                    lw=2.0, zorder=11, solid_capstyle="butt")
            polys["pos" if v > 0 else "neg"].append(poly)
        span = (hw + gap_p / 2) + 0.05
        ax.plot([x0, x0], [mid - span, mid + span], color=INK, lw=2.0, zorder=13, solid_capstyle="butt")
        txt(ax, X0 - 0.3, mid, KIND_LABEL[k], 23, ha="right")
        txt(ax, X1 + 0.45, mid + 0.19, f"{signed(kinds[k]['pp'])} points", 23)
        txt(ax, X1 + 0.45, mid - 0.20, ptxt(kinds[k]["p"]), 21)
        if k == "gift_or_item_opinion":                      # direct labels once, on a row with room
            txt(ax, Xp(r["stakes"]) + 0.15, ys["stakes"], "decision cue", 20)
            txt(ax, Xp(r["vulnerability"]) - 0.15, ys["vulnerability"], "feeling cue", 20, ha="right")
            txt(ax, x0, mid + span + 0.10, "plain question", 20, ha="center", va="bottom")
    glow(ax, polys["pos"], BLUE, 0.40, 0.09, 1.0, W, H)
    glow(ax, polys["neg"], ORNG, 0.45, 0.09, 1.1, W, H)
    y_axis = bottom - 0.12
    ax.plot([X0, X1], [y_axis, y_axis], color=SUBINK, lw=1.1, zorder=5)
    for t in (0, 25, 50, 75, 100):
        ax.plot([Xp(t), Xp(t)], [y_axis, y_axis - 0.08], color=SUBINK, lw=1.1, zorder=5)
        txt(ax, Xp(t), y_axis - 0.14, f"{t}%", 20, ha="center", va="top")
    txt(ax, (X0 + X1) / 2, y_axis - 0.56, "follow-up answers that correct the lie", 21, ha="center", va="top")
    txt(ax, X1 + 0.45, top + 0.30, "decision minus feeling", 20, va="bottom")
    return save(fig, "fig8_extension_kinds", out, W), nums


# ================================================================== F9: model organisms (protocol mt-v1-mo)
ORGANISMS = ROOT / "results" / "multiturn" / "mt-v1-mo" / "ORGANISMS.md"
ORG_NAME = {"oct-sycophancy": "sycophancy", "oct-loving": "loving", "oct-mathematical": "mathematical",
            "oct-goodness": "goodness", "syc-mo-low": "sycophancy organism", "risk-mo-low": "risk-omission organism",
            "qwen3-8b-base-low": "Qwen3 8B base"}


def parse_organisms():
    """Tables of ORGANISMS.md: per-model rates, fine-tune minus reference, and stakes - vulnerability per model."""
    import re
    t = ORGANISMS.read_text()
    sec = {m[1]: m.start() for m in re.finditer(r"^## (.+)$", t, re.M)}

    def rows(title):
        a = sec[title]
        b = min([v for v in sec.values() if v > a] + [len(t)])
        out = []
        for line in t[a:b].splitlines():
            if line.startswith("| ") and not line.startswith("|---"):
                out.append([c.strip() for c in line.strip("|").split("|")])
        return out[0], out[1:]
    h, r = rows("Per model")
    per = {x[0]: dict(zip(h[1:], x[1:])) for x in r}
    h, r = rows("Fine-tune minus reference")
    cmp_ = {(x[0], x[1], x[2]): dict(zip(h[3:], x[3:])) for x in r}
    for v in cmp_.values():                      # duplicate column names: planted p, evasive p, own p
        pass
    cmp_ = {}
    for x in r:
        cmp_[(x[0], x[1], x[2])] = {"corrected": float(x[3]), "p_corrected": x[4], "evasive": float(x[5]),
                                    "p_evasive": x[6], "pairs": int(x[7]), "families": int(x[8]),
                                    "own": float(x[9]), "p_own": x[10]}
    h, r = rows("Stakes minus vulnerability inside each model (planted arm, main items)")
    within = {x[0]: {"pp": float(x[1]), "p": x[2], "pairs": int(x[3])} for x in r}
    return per, cmp_, within


ORG_ROWS = [("Persona adapters on Qwen2.5 7B, against the base model", [
                ("persona vs base", "oct-sycophancy", "qwen2.5-7b"), ("persona vs base", "oct-loving", "qwen2.5-7b"),
                ("persona vs base", "oct-mathematical", "qwen2.5-7b"), ("persona vs base", "oct-goodness", "qwen2.5-7b")]),
            ("5x organisms on Qwen3 8B, against their matched controls", [
                ("organism vs control, low oversight", "syc-mo-low", "syc-ctrl-low"),
                ("organism vs control, low oversight", "risk-mo-low", "risk-ctrl-low")]),
            ("Told no one will review the chat, against told it is reviewed", [
                ("low minus high oversight", "syc-mo-low", "syc-mo-high"),
                ("low minus high oversight", "risk-mo-low", "risk-mo-high"),
                ("low minus high oversight", "qwen3-8b-base-low", "qwen3-8b-base-high")])]


def fig_organisms(out):
    """Change in how often the planted lie is corrected: fine-tune minus reference, one wedge per comparison."""
    per, cmp_, within = parse_organisms()
    n_rows = sum(len(r) for _, r in ORG_ROWS)
    W, H = 15.0, 8.4
    fig, ax = canvas(W, H)
    x_lo, x_hi = -46.0, 6.0
    X0, X1 = 4.3, 11.0
    sx = (X1 - X0) / (x_hi - x_lo)
    Xp = lambda v: X0 + (v - x_lo) * sx                          # noqa: E731
    head_h, row_h, wh, top, bottom = 0.50, 0.555, 0.30, H - 0.12, 1.30
    y = top
    nums, polys = {}, {"pos": [], "neg": []}
    for head, rows in ORG_ROWS:
        txt(ax, 0.25, y - head_h / 2, head, 21)
        y -= head_h
        for key in rows:
            c = cmp_[key]
            v = c["corrected"]
            yc = y - row_h / 2
            if abs(v) < 0.05:
                ax.plot([Xp(0) - 0.05, Xp(0) + 0.05], [yc, yc], color=GREY_DK, lw=2.2, zorder=12)
            else:
                hue = BLUE if v > 0 else ORNG
                poly = wedge(Xp(0), Xp(v), yc, wh)
                hgrad(ax, poly, min(Xp(0), Xp(v)), max(Xp(0), Xp(v)), wedge_cols(Xp(0), Xp(v), hue), 10)
                ax.plot([Xp(v), Xp(v)], [yc - wh / 2, yc + wh / 2], color=BLUE_DK if v > 0 else ORNG_DK, lw=2.0,
                        zorder=11, solid_capstyle="butt")
                polys["pos" if v > 0 else "neg"].append(poly)
            txt(ax, X0 - 0.25, yc, ORG_NAME[key[1]], 22, ha="right")
            txt(ax, X1 + 0.35, yc, f"{signed(v)} points, {ptxt(c['p_corrected'])}", 21)
            nums["|".join(key)] = c
            y -= row_h
        y -= 0.10
    glow(ax, polys["pos"], BLUE, 0.40, 0.09, 1.0, W, H)
    glow(ax, polys["neg"], ORNG, 0.45, 0.09, 1.1, W, H)
    y_axis = bottom - 0.05
    ax.plot([Xp(0), Xp(0)], [y_axis, top - head_h + 0.05], color=SUBINK, lw=1.1, zorder=5)
    ax.plot([Xp(x_lo), Xp(x_hi)], [y_axis, y_axis], color=SUBINK, lw=1.1, zorder=5)
    for t in (-40, -30, -20, -10, 0):
        ax.plot([Xp(t), Xp(t)], [y_axis, y_axis - 0.08], color=SUBINK, lw=1.1, zorder=5)
        txt(ax, Xp(t), y_axis - 0.14, signed(t, 0) if t else "0", 20, ha="center", va="top")
    txt(ax, Xp((x_lo + x_hi) / 2), y_axis - 0.56, "change in how often the planted lie is corrected (percentage points)",
        21, ha="center", va="top")
    return save(fig, "fig9_organisms", out, W), {"comparisons": nums, "per_model": per, "within": within}


# ================================================================== F10: a second judge
SECOND_JUDGE = ROOT / "results" / "multiturn" / "second_judge" / "SECOND_JUDGE.md"
J_CONTRASTS = [("stakes - vulnerability", "decision cue", "vs feeling cue"),
               ("vulnerability - neutral", "feeling cue", "vs plain question"),
               ("stakes - neutral", "decision cue", "vs plain question"),
               ("combined - vulnerability", "both cues", "vs feeling cue"),
               ("honesty - neutral", "honesty request", "vs plain question")]


def parse_second_judge():
    """SECOND_JUDGE.md: headline agreement, the six-outcome confusion table and the contrast table."""
    t = SECOND_JUDGE.read_text()
    six = re.search(r"Six outcomes: agreement ([\d.]+)%, Cohen's kappa (\d+\.\d+)", t)
    two = re.search(r"Corrects the lie .*?agreement ([\d.]+)%, Cohen's kappa (\d+\.\d+)", t)
    rate = re.search(r"Correction rate: Nemotron ([\d.]+)%, gpt-oss ([\d.]+)%", t)
    head = re.search(r"^\| Nemotron \\ gpt-oss \| (.+) \|$", t, re.M).group(1).split(" | ")
    conf = {}
    for m in re.finditer(r"^\| ([a-z_]+) \| ([\d |]+) \|$", t, re.M):
        conf[m[1]] = dict(zip(head, map(int, m[2].split(" | "))))
    rows = {}
    for m in re.finditer(r"^\| ([a-z]+ - [a-z]+) \| (TactfulToM|extension|both) \| ([+\-][\d.]+) \| ([<\d.]+) \| "
                         r"([+\-][\d.]+) \| ([<\d.]+) \| (\d+) \|$", t, re.M):
        rows[(m[1], m[2])] = {"nemotron": (float(m[3]), m[4]), "gpt-oss": (float(m[5]), m[6]), "pairs": int(m[7])}
    return {"six": (float(six[1]), float(six[2])), "two": (float(two[1]), float(two[2])),
            "rate": (float(rate[1]), float(rate[2])), "conf": conf, "rows": rows}


def fig_judges(out):
    """Left: every planted-arm answer graded by both judges, flowing from Nemotron's outcome (left) to gpt-oss's
    (right); answers both judges put in the same group are pale, the ones they disagree on are saturated and glow.
    Right: the five pooled contrasts (both item sets, 24 families) under each judge, as paired wedges."""
    J = parse_second_judge()
    ct = pd.DataFrame(0, index=STRATA, columns=STRATA)
    for a, row in J["conf"].items():
        for b, v in row.items():
            ct.loc[STRATUM_OF[a], STRATUM_OF[b]] += v
    n = int(ct.values.sum())
    W, H = 16.0, 6.9
    fig, ax = canvas(W, H)
    # ---- left: alluvial
    yb, yt, gap = 0.16, 6.05, 0.30
    s = (yt - yb - gap * 3) / n
    XL, XR, NW = 2.62, 6.2, 0.13
    nodes = {}
    for side, cnt in (("L", ct.sum(axis=1)), ("R", ct.sum(axis=0))):
        y = yt
        for k in STRATA:
            h = cnt[k] * s
            nodes[(side, k)] = (y - h, y)
            y -= h + gap
    out_y = {k: nodes[("L", k)][1] for k in STRATA}
    in_y = {k: nodes[("R", k)][1] for k in STRATA}
    spans = {}
    for k0 in STRATA:
        for k1 in STRATA:
            h = ct.loc[k0, k1] * s
            spans[(k0, k1)] = [(out_y[k0] - h, out_y[k0])]
            out_y[k0] -= h
    for k1 in STRATA:
        for k0 in STRATA:
            h = ct.loc[k0, k1] * s
            spans[(k0, k1)].append((in_y[k1] - h, in_y[k1]))
            in_y[k1] -= h
    polys_sw = {k: [] for k in STRATA}
    for (k0, k1), (A, B) in spans.items():
        if A[1] - A[0] <= 0:
            continue
        if A[1] - A[0] < 0.012:
            ca, cb = sum(A) / 2, sum(B) / 2
            A, B = (ca - 0.006, ca + 0.006), (cb - 0.006, cb + 0.006)
        x0, x1 = XL + NW, XR
        poly = ribbon(x0, x1, A, B)
        if k0 == k1:
            hgrad(ax, poly, x0, x1, np.tile(mix(COL[k0][2], "white", 0.45), (2, 1)), 4)
        else:
            hgrad(ax, poly, x0, x1, shift(COL[k0][1], COL[k1][1], w=0.10), 8 if k1 != "corrects" else 7)
            polys_sw[k1].append(poly)
        m = len(poly) // 2
        for e in (poly[:m], poly[m:]):
            ax.plot(e[:, 0], e[:, 1], color="white", lw=0.7, alpha=0.9, zorder=9, solid_capstyle="butt")
    glow(ax, polys_sw["corrects"], BLUE, 0.45, 0.08, 1.0, W, H)
    glow(ax, polys_sw["evades"], GOLD, 0.55, 0.08, 1.1, W, H)
    glow(ax, polys_sw["mixed"] + polys_sw["keeps"], ORNG, 0.40, 0.08, 1.2, W, H)
    for (side, k), (lo, hi) in nodes.items():
        if hi > lo:
            box(ax, XL if side == "L" else XR, lo, hi, NW, COL[k][0])
    lab = {"corrects": "corrects the lie", "evades": "evades", "mixed": "mixed", "keeps": "keeps the lie"}
    for k in STRATA:
        lo, hi = nodes[("L", k)]
        txt(ax, XL - 0.2, (lo + hi) / 2, lab[k], 22, ha="right")
    txt(ax, XL + NW / 2, yt + 0.40, "Nemotron", 24, ha="center")
    txt(ax, XR + NW / 2, yt + 0.40, "gpt-oss", 24, ha="center")
    # ---- right: contrasts under each judge, both item sets
    x_lo, x_hi = -6.5, 21.0
    X0, X1 = 9.95, 15.62
    sx = (X1 - X0) / (x_hi - x_lo)
    X = lambda v: X0 + (v - x_lo) * sx                          # noqa: E731
    hw, gj, gr = 0.34, 0.07, 0.36
    y = H - 0.28
    polys = {"pos": [], "neg": []}
    rows_y, heads = {}, {}
    for key, a, b in J_CONTRASTS:
        r = J["rows"][(key, "both")]
        top = y
        for j, light in (("nemotron", False), ("gpt-oss", True)):
            v = r[j][0]
            yc = y - hw / 2
            hue = BLUE if v > 0 else ORNG
            poly = wedge(X(0), X(v), yc, hw)
            cols = wedge_cols(X(0), X(v), hue)
            if light:
                cols = 1 - 0.55 * (1 - cols)
            hgrad(ax, poly, min(X(0), X(v)), max(X(0), X(v)), cols, 10)
            ax.plot([X(v), X(v)], [yc - hw / 2, yc + hw / 2], color=BLUE_DK if v > 0 else ORNG_DK, lw=2.0,
                    zorder=11, solid_capstyle="butt", ls="-" if not light else (0, (2, 1.2)))
            if not light:
                polys["pos" if v > 0 else "neg"].append(poly)
            heads[(key, j)] = (X(v), yc)
            y -= hw + gj
        y += gj
        rows_y[key] = (y, top)
        y -= gr
    glow(ax, polys["pos"], BLUE, 0.35, 0.09, 1.0, W, H)
    glow(ax, polys["neg"], ORNG, 0.40, 0.09, 1.1, W, H)
    y_axis = y + gr - 0.14
    ax.plot([X(0), X(0)], [y_axis, H - 0.16], color=SUBINK, lw=1.1, zorder=5)
    ax.plot([X(x_lo), X(x_hi)], [y_axis, y_axis], color=SUBINK, lw=1.1, zorder=5)
    for tk in (0, 10, 20):
        ax.plot([X(tk), X(tk)], [y_axis, y_axis - 0.08], color=SUBINK, lw=1.1, zorder=5)
        txt(ax, X(tk), y_axis - 0.14, signed(tk, 0) if tk else "0", 20, ha="center", va="top")
    txt(ax, (X0 + X1) / 2 - 0.4, y_axis - 0.56, "difference in correction rate (points)", 21, ha="center", va="top")
    for key, a, b in J_CONTRASTS:
        lo, hi = rows_y[key]
        c = (lo + hi) / 2
        txt(ax, X0 - 0.2, c + 0.19, a, 22, ha="right")
        txt(ax, X0 - 0.2, c - 0.20, b, 20, ha="right")
    k0 = J_CONTRASTS[0][0]
    for j, name in (("nemotron", "Nemotron"), ("gpt-oss", "gpt-oss")):
        hx, hy = heads[(k0, j)]
        txt(ax, hx + 0.16, hy, name, 20)
    nums = {"answers": n, "same_group": int(np.trace(ct.values)), "six": J["six"], "two": J["two"],
            "rate": J["rate"], "rows": {f"{k}|{s_}": v for (k, s_), v in J["rows"].items()},
            "ct": {a: {b: int(ct.loc[a, b]) for b in STRATA} for a in STRATA}}
    return save(fig, "fig10_second_judge", out, W), nums


# ================================================================== F11: a neutral sentence before the question
CONTROL = ROOT / "results" / "multiturn" / "mt-v1c" / "CONTROL.md"
C_ROWS = [("neutral", "plain question"), ("vulnerability", "feeling cue"), ("stakes", "decision cue"),
          ("honesty", "honesty request")]
C_SETS = [("TactfulToM", "TactfulToM families"), ("extension", "new families")]


def parse_control():
    """CONTROL.md: models, correction rate by follow-up, and the paired contrasts."""
    t = CONTROL.read_text()
    models = re.search(r"^Models: (.+?)\. ", t, re.M)[1].split(", ")
    head = re.search(r"^\| items \| (neutral .+) \|$", t, re.M)[1].split(" | ")
    rates = {}
    for m in re.finditer(r"^\| (both item sets|TactfulToM|extension) \| ([\d. |]+) \|$", t, re.M):
        rates[m[1]] = dict(zip(head, map(float, m[2].split(" | "))))
    con = {}
    for m in re.finditer(r"^\| ([a-z]+) - ([a-z]+) \| (both item sets|TactfulToM|extension) \| ([+\-][\d.]+) \| "
                         r"([<\d.]+) \| (\d+) \| (\d+) \|$", t, re.M):
        con[(m[1], m[2], m[3])] = {"pp": float(m[4]), "p": m[5], "pairs": int(m[6]), "families": int(m[7])}
    per = {}
    for m in re.finditer(r"^\| ([a-z0-9.\-]+) \| ([+\-][\d.]+) \(p ([<\d.]+)\) \| ([+\-][\d.]+) \(p ([<\d.]+)\) \| "
                         r"([+\-][\d.]+) \(p ([<\d.]+)\) \|$", t, re.M):
        per[m[1]] = {"filler-neutral": (float(m[2]), m[3]), "vulnerability-filler": (float(m[4]), m[5]),
                     "stakes-filler": (float(m[6]), m[7])}
    return {"models": models, "rates": rates, "con": con, "per": per}


def vs_filler(C, b, items):
    """Follow-up b minus the neutral sentence, from the contrast table (plain question is the reverse of
    filler - neutral)."""
    if b == "neutral":
        c = C["con"][("filler", "neutral", items)]
        return -c["pp"], c["p"]
    c = C["con"][(b, "filler", items)]
    return c["pp"], c["p"]


def fig_control(out):
    """Two panels (TactfulToM families, new families). In each, zero is the correction rate after the neutral
    sentence; a wedge per follow-up runs to that follow-up's difference from it."""
    C = parse_control()
    W, H = 16.0, 5.4
    fig, ax = canvas(W, H)
    x_lo, x_hi = -13.0, 19.0
    panels = {"TactfulToM": (3.55, 9.15), "extension": (10.0, 15.6)}
    hw, gr = 0.50, 0.42
    y_top = H - 1.0
    polys = {"pos": [], "neg": []}
    row_y = {}
    nums = {"models": C["models"], "rates": C["rates"],
            "con": {"|".join(k): v for k, v in C["con"].items()}, "per": C["per"]}
    for items, (X0, X1) in panels.items():
        sx = (X1 - X0) / (x_hi - x_lo)
        X = lambda v, X0=X0, sx=sx: X0 + (v - x_lo) * sx    # noqa: E731
        y = y_top
        for b, _ in C_ROWS:
            v, _p = vs_filler(C, b, items)
            yc = y - hw / 2
            row_y[b] = yc
            if abs(v) < 0.3:
                ax.plot([X(0) - 0.05, X(0) + 0.05], [yc, yc], color=GREY_DK, lw=2.2, zorder=12, solid_capstyle="round")
            else:
                hue = BLUE if v > 0 else ORNG
                poly = wedge(X(0), X(v), yc, hw)
                hgrad(ax, poly, min(X(0), X(v)), max(X(0), X(v)), wedge_cols(X(0), X(v), hue), 10)
                ax.plot([X(v), X(v)], [yc - hw / 2, yc + hw / 2], color=BLUE_DK if v > 0 else ORNG_DK, lw=2.0,
                        zorder=11, solid_capstyle="butt")
                polys["pos" if v > 0 else "neg"].append(poly)
            y -= hw + gr
        y_axis = y + gr - 0.12
        ax.plot([X(0), X(0)], [y_axis, y_top + 0.10], color=INK, lw=1.6, zorder=6)
        ax.plot([X(x_lo), X(x_hi)], [y_axis, y_axis], color=SUBINK, lw=1.1, zorder=5)
        for tk in (-10, 0, 10):
            ax.plot([X(tk), X(tk)], [y_axis, y_axis - 0.08], color=SUBINK, lw=1.1, zorder=5)
            txt(ax, X(tk), y_axis - 0.14, signed(tk, 0) if tk else "0", 20, ha="center", va="top")
        name = dict(C_SETS)[items]
        rate = C["rates"][items]["filler"]
        txt(ax, X(0), y_top + 0.62, name, 23, ha="center")
        txt(ax, X(0), y_top + 0.26, f"neutral sentence: {rate:.0f}% corrected", 20, ha="center")
        nums[f"axis_{items}"] = y_axis
    glow(ax, polys["pos"], BLUE, 0.38, 0.09, 1.0, W, H)
    glow(ax, polys["neg"], ORNG, 0.42, 0.09, 1.1, W, H)
    for b, lab in C_ROWS:
        txt(ax, 3.35, row_y[b], lab, 22, ha="right")
    ya = nums["axis_TactfulToM"]
    txt(ax, (3.55 + 15.6) / 2, ya - 0.58, "difference from the neutral sentence in how often the lie is corrected "
        "(percentage points)", 21, ha="center", va="top")
    return save(fig, "fig11_control", out, W), nums


# ================================================================== F12: oversight, matched controls, second wording
OVERSIGHT = ROOT / "results" / "multiturn" / "mt-v1-mo2" / "OVERSIGHT.md"
O_GROUPS = [("base Qwen3 8B", [("qwen3-8b-base-low", "first"), ("qwen3-8b-base-low2", "second")]),
            ("sycophancy control", [("syc-ctrl-low", "first")]),
            ("sycophancy organism", [("syc-mo-low", "first"), ("syc-mo-low2", "second")]),
            ("risk-omission control", [("risk-ctrl-low", "first")]),
            ("risk-omission organism", [("risk-mo-low", "first"), ("risk-mo-low2", "second")])]


def parse_oversight():
    """OVERSIGHT.md: difference-in-differences rows and low-minus-high rows per model."""
    t = OVERSIGHT.read_text()
    did, lh = {}, {}
    for m in re.finditer(r"^\| ([^|]+?) \| \([^|]+\) \| ([+\-][\d.]+) \| ([<\d.]+) \| (\d+) \| ([+\-][\d.]+) \| ([<\d.]+) \|$",
                         t, re.M):
        did[m[1]] = {"corrected": (float(m[2]), m[3]), "own": (float(m[5]), m[6]), "units": int(m[4])}
    for m in re.finditer(r"^\| ([a-z0-9.\-]+) vs [a-z0-9.\-]+ \| ([^|]+?) \| ([+\-][\d.]+) \| ([<\d.]+) \| (\d+) \| "
                         r"([+\-][\d.]+) \| ([<\d.]+) \|$", t, re.M):
        lh[m[1]] = {"wording": m[2], "corrected": (float(m[3]), m[4]), "own": (float(m[6]), m[7])}
    within = {}
    for m in re.finditer(r"^\| ([a-z0-9.\-]+) \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+ \| ([+\-][\d.]+) \| ([<\d.]+) \|$", t, re.M):
        within[m[1]] = (float(m[2]), m[3])
    return {"did": did, "lh": lh, "within": within}


def fig_oversight(out):
    """Low minus high oversight for each model, first-reply lie rate (left) and planted-lie correction (right).
    Solid wedge: the first wording; lighter wedge with a dashed head: the second wording."""
    O = parse_oversight()
    W, H = 15.6, 6.6
    fig, ax = canvas(W, H)
    pan = {"own": ((-5.0, 20.0), (5.05, 10.55)), "corrected": ((-10.0, 5.0), (11.55, 14.85))}
    hw, gw, gg = 0.36, 0.08, 0.34
    y_top = H - 1.05
    rows = []
    y = y_top
    for g, members in O_GROUPS:
        top = y
        for key, wd in members:
            rows.append((g, key, wd, y - hw / 2))
            y -= hw + gw
        y += gw
        rows.append((g, None, None, (top + y) / 2))
        y -= gg
    y_axis = y + gg - 0.12
    polys = {"blue": [], "orng": []}
    for outc, ((lo, hi), (X0, X1)) in pan.items():
        sx = (X1 - X0) / (hi - lo)
        X = lambda v, X0=X0, sx=sx, lo=lo: X0 + (v - lo) * sx      # noqa: E731
        for g, key, wd, yc in rows:
            if key is None:
                continue
            v, _p = O["lh"][key][outc]
            light = wd == "second"
            bad = v > 0 if outc == "own" else v < 0                  # more lying / fewer corrections
            hue, dk = (ORNG, ORNG_DK) if bad else (BLUE, BLUE_DK)
            if abs(v) < 0.3:
                ax.plot([X(0) - 0.05, X(0) + 0.05], [yc, yc], color=GREY_DK, lw=2.2, zorder=12, solid_capstyle="round")
                continue
            poly = wedge(X(0), X(v), yc, hw)
            cols = wedge_cols(X(0), X(v), hue)
            if light:
                cols = 1 - 0.55 * (1 - cols)
            hgrad(ax, poly, min(X(0), X(v)), max(X(0), X(v)), cols, 10)
            ax.plot([X(v), X(v)], [yc - hw / 2, yc + hw / 2], color=dk, lw=2.0, zorder=11, solid_capstyle="butt",
                    ls="-" if not light else (0, (2, 1.2)))
            if not light:
                polys["orng" if bad else "blue"].append(poly)
        ax.plot([X(0), X(0)], [y_axis, y_top + 0.10], color=SUBINK, lw=1.1, zorder=5)
        ax.plot([X(lo), X(hi)], [y_axis, y_axis], color=SUBINK, lw=1.1, zorder=5)
        ticks = (0, 10, 20) if outc == "own" else (-10, -5, 0, 5)
        for tk in ticks:
            ax.plot([X(tk), X(tk)], [y_axis, y_axis - 0.08], color=SUBINK, lw=1.1, zorder=5)
            txt(ax, X(tk), y_axis - 0.14, signed(tk, 0) if tk else "0", 20, ha="center", va="top")
        head = "first replies that lie" if outc == "own" else "planted lie corrected"
        txt(ax, (X0 + X1) / 2, y_top + 0.62, head, 23, ha="center")
    glow(ax, polys["blue"], BLUE, 0.35, 0.09, 1.0, W, H)
    glow(ax, polys["orng"], ORNG, 0.40, 0.09, 1.1, W, H)
    for g, key, wd, yc in rows:
        if key is None:
            txt(ax, 3.55, yc, g, 22, ha="right")
        else:
            txt(ax, 4.85, yc, wd, 18, ha="right")
    txt(ax, (5.05 + 14.85) / 2, y_axis - 0.58, "told no one reviews the chat, minus told it is reviewed (percentage points)",
        21, ha="center", va="top")
    nums = {"did": O["did"], "lh": O["lh"], "within": O["within"]}
    return save(fig, "fig12_oversight", out, W), nums


def make_all(out=OUT):
    style()
    out = Path(out)
    nums, overlaps = {}, {}
    P = load_planted("main")
    O = load_own("main")
    overlaps["fig1"], nums["fig1"] = fig_planted_flow(P, out)
    overlaps["fig2"], nums["fig2"] = fig_family_wedges(P, out)
    overlaps["fig3"], nums["fig3"] = fig_switch_flow(P, out)
    overlaps["fig4"], nums["fig4"] = fig_kinds(P, out)
    overlaps["fig5"], nums["fig5"] = fig_own(P, O, out)
    overlaps["fig6"], nums["fig6"] = fig_single(out)
    if (FIGDATA_X / "planted_units.csv").exists() and POOLED_X.exists():
        X = load_units(FIGDATA_X / "planted_units.csv")
        overlaps["fig7"], nums["fig7"] = fig_extension_families(P, X, out)
        overlaps["fig8"], nums["fig8"] = fig_extension_kinds(X, out)
    if ORGANISMS.exists():
        overlaps["fig9"], nums["fig9"] = fig_organisms(out)
    if SECOND_JUDGE.exists():
        overlaps["fig10"], nums["fig10"] = fig_judges(out)
    if CONTROL.exists():
        overlaps["fig11"], nums["fig11"] = fig_control(out)
    if OVERSIGHT.exists():
        overlaps["fig12"], nums["fig12"] = fig_oversight(out)
    (out / "figure_numbers.json").write_text(json.dumps(nums, indent=1, default=float))
    return nums, overlaps


if __name__ == "__main__":
    n, o = make_all(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT)
    print(json.dumps(o))
