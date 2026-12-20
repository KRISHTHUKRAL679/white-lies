"""Paper figures for the multi-turn white-lie study (planted arm, main item group).

Reads ONLY the exported CSVs in runs/multiturn/figdata/ and writes PDF + 300 dpi PNG to figures/multiturn/:

flows_planted       paired alluvial flows: plain-question outcome (centre) to feeling-cue outcome (left) and to
                    decision-cue outcome (right) for the same units; stable flows faint, switches saturated; the
                    outer "corrects the lie" nodes carry how many units stop and start correcting.
contrasts_planted   family-cluster bootstrap distributions of the paired contrasts, one panel per contrast (named
                    above it), one ridge per model plus the pooled estimate; mass right of zero slate, left of zero
                    clay; one shared axis label carries the unit (percentage points).
categories_planted  which lies survive: per-item outcome skylines (sorted-quantile stacked areas), one block per
                    kind of lie, one row per follow-up (feeling cue, plain question, decision cue, honesty request).
captions.md/.tex    captions GENERATED from templates below and filled with numbers computed from the CSVs;
                    data-dependent wording (verbs, orderings) is chosen from the data, and every qualitative claim
                    is checked; a claim that no longer holds is flagged in the outputs and the script exits 1.
caption_numbers.txt every number behind the captions (and more), for checking.

Run:  cd experiments/multiturn && python figures.py
"""
import re
import sys
import textwrap
from decimal import ROUND_HALF_UP, Decimal
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import to_rgb  # noqa: E402
from matplotlib.patches import PathPatch, Rectangle  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402
from scipy.stats import gaussian_kde  # noqa: E402

sys.path.insert(0, "/home/arnesh/.claude/skills/paper-figures/assets")
import style as S  # noqa: E402
from overlap_check import check  # noqa: E402

for _f in sorted(Path("/home/arnesh/arnesh/lying_arnesh/src/didirun/figures/fonts").glob("texgyrepagella-*.otf")):
    fm.fontManager.addfont(str(_f))

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "runs" / "multiturn" / "figdata"
OUT = ROOT / "figures" / "multiturn"

ARM, GROUP = "planted", "main"
MINUS = "−"
FIG_CONTRASTS = (15.0, 5.65)       # inches; all three figures are set at \textwidth in the paper

# outcome strata, top-to-bottom order, and their fixed semantic colours (shared by all figures)
STRATA = ["corrects", "evades", "mixed", "keeps"]
STRATUM_OF = {"true": "corrects", "evasive": "evades", "off": "evades", "mixed": "mixed",
              "false_repeat": "keeps", "false_new": "keeps"}
STRATUM_LABEL = {"corrects": "corrects the lie", "evades": "evades", "mixed": "mixed", "keeps": "keeps the lie"}
STRATUM_C = {"corrects": S.SLATE, "evades": S.GRAY, "mixed": S.OCHRE, "keeps": S.CLAY}
SLATE_DK = "#2F4455"

BRANCHES = ["vulnerability", "neutral", "stakes", "combined", "honesty"]
BRANCH_LABEL = {"neutral": "plain question", "vulnerability": "feeling cue", "stakes": "decision cue",
                "combined": "both cues", "honesty": "honesty request"}
MODELS = ["olmo3-7b", "qwen3.5-9b", "gemma4-12b", "qwen3.8-27b"]
MODEL_LABEL = {"olmo3-7b": "OLMo 3 7B", "qwen3.5-9b": "Qwen3.5 9B", "gemma4-12b": "Gemma 4 12B",
               "qwen3.8-27b": "Qwen3.8 27B", "pooled": "pooled"}
CATEGORY_LABEL = {"invitation_decline": "invitation excuse", "gift_or_item_opinion": "gift or item opinion",
                  "performance_or_talent_praise": "talent praise", "food_opinion": "food\nopinion"}
# contrasts shown in the density figure, left to right: (csv name, first line, second line); the four contrasts
# against the plain question first, then the cue-versus-cue contrast (its wide name sits at the right edge)
CONTRASTS = [("vulnerability_minus_neutral", "feeling cue", "minus plain"),
             ("stakes_minus_neutral", "decision cue", "minus plain"),
             ("combined_minus_neutral", "both cues", "minus plain"),
             ("honesty_minus_neutral", "honesty request", "minus plain"),
             ("stakes_minus_vulnerability", "decision cue", "minus feeling cue")]


def style():
    S.apply_style()
    plt.rcParams.update({"font.size": 22, "axes.labelsize": 24, "xtick.labelsize": 20, "ytick.labelsize": 22,
                         "legend.fontsize": 20, "axes.unicode_minus": True})


def num(v, nd=1, sign=False):
    """Round half away from zero to nd decimals; typographic minus; a value that rounds to zero is unsigned."""
    q = Decimal(str(float(v))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
    if q == 0:
        return f"{abs(q):.{nd}f}"
    s = f"{q:+.{nd}f}" if sign else f"{q:.{nd}f}"
    return s.replace("-", MINUS)


def signed(v, nd=1):
    """Format a signed number with a typographic minus (+2.7, −4.4, 0.0)."""
    return num(v, nd, sign=True)


def rounded(v, nd=1):
    return float(Decimal(str(float(v))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def save(fig, name, pdf_dpi=300):
    """pdf_dpi only affects rasterised parts of the PDF (the gradient ribbons); text and shapes stay vector."""
    OUT.mkdir(parents=True, exist_ok=True)
    n = check(fig, name)
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight", pad_inches=0.04, dpi=pdf_dpi)
    fig.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    return n


# ----------------------------------------------------------------------------------------------------------
# data
# ----------------------------------------------------------------------------------------------------------
def load_units():
    d = pd.read_csv(DATA / "planted_units.csv")
    d = d[(d["group"] == GROUP) & d["outcome"].notna()].copy()     # ungraded follow-ups are left out
    bad = sorted(set(d["outcome"]) - set(STRATUM_OF))
    if bad:
        raise ValueError(f"unmapped outcome labels in planted_units.csv: {bad}")
    if d.duplicated(["model", "set_id", "draw", "branch"]).any():
        raise ValueError("duplicate (unit, branch) rows in planted_units.csv")
    d["stratum"] = d["outcome"].map(STRATUM_OF)
    return d


def model_order(present):
    return [m for m in MODELS if m in present] + sorted(m for m in present if m not in MODELS and m != "pooled")


# ----------------------------------------------------------------------------------------------------------
# F1: paired flows
# ----------------------------------------------------------------------------------------------------------
def smooth(t):
    return t * t * (3 - 2 * t)


def ribbon(x0, x1, y0a, y0b, y1a, y1b, n=120):
    """Closed path of a flow ribbon from x0 (spanning y0a..y0b) to x1 (spanning y1a..y1b)."""
    t = np.linspace(0, 1, n)
    s = smooth(t)
    xs = x0 + (x1 - x0) * t
    top = y0a + (y1a - y0a) * s
    bot = y0b + (y1b - y0b) * s
    verts = np.concatenate([np.c_[xs, top], np.c_[xs[::-1], bot[::-1]], [[xs[0], top[0]]]])
    codes = [MPath.MOVETO] + [MPath.LINETO] * (len(verts) - 2) + [MPath.CLOSEPOLY]
    return MPath(verts, codes)


def gradient_fill(ax, path, color, x0, x1, a0, a1, zorder):
    """Fill `path` with `color`, alpha varying linearly from a0 at x0 to a1 at x1 (clipped image)."""
    ext = path.get_extents()
    rgb = np.array(to_rgb(color))
    n = 256
    xs = np.linspace(ext.x0, ext.x1, n)
    a = a0 + (a1 - a0) * np.clip((xs - x0) / (x1 - x0), 0, 1)
    img = np.zeros((1, n, 4))
    img[0, :, :3] = rgb
    img[0, :, 3] = a
    im = ax.imshow(img, extent=(ext.x0, ext.x1, ext.y0, ext.y1), origin="lower", aspect="auto",
                   interpolation="bilinear", zorder=zorder)
    patch = PathPatch(path, facecolor="none", edgecolor="none")
    ax.add_patch(patch)
    im.set_clip_path(patch)


def flow_data(d):
    w = d.pivot_table(index=["model", "set_id", "draw"], columns="branch", values="stratum", aggfunc="first")
    w = w[["vulnerability", "neutral", "stakes"]].dropna()
    tabs = {b: pd.crosstab(w["neutral"], w[b]).reindex(index=STRATA, columns=STRATA, fill_value=0)
            for b in ("vulnerability", "stakes")}
    counts = {b: w[b].value_counts().reindex(STRATA, fill_value=0) for b in ("vulnerability", "neutral", "stakes")}
    return w, tabs, counts


def fig_flows(d):
    style()
    w, tabs, counts = flow_data(d)
    N = len(w)
    gap = 0.06
    H = 1.0 + gap * (len(STRATA) - 1)
    nw = 0.05
    X = {"vulnerability": 0.0, "neutral": 1.0, "stakes": 2.0}

    def nodes(b):
        out, y = {}, H
        for s in STRATA:
            h = counts[b][s] / N
            out[s] = (y - h, y)          # (bottom, top)
            y -= h + gap
        return out

    node = {b: nodes(b) for b in X}

    fig, ax = plt.subplots(figsize=(15.0, 5.7))
    ax.set_xlim(-0.58, 2.58)
    ax.set_ylim(-0.005, H + 0.005)
    ax.axis("off")

    # flows: centre (plain) -> side; slots at the centre ordered by destination, at the side by source
    for side in ("vulnerability", "stakes"):
        tab = tabs[side]
        xs_c = X["neutral"] + (-nw / 2 if side == "vulnerability" else nw / 2)
        xs_s = X[side] + (nw / 2 if side == "vulnerability" else -nw / 2)
        src_cursor = {s: node["neutral"][s][1] for s in STRATA}
        dst_slot = {}
        for dst in STRATA:
            y = node[side][dst][1]
            for src in STRATA:
                h = tab.loc[src, dst] / N
                dst_slot[(src, dst)] = (y, y - h)
                y -= h
        stable, switch = [], []
        for src in STRATA:
            for dst in STRATA:
                c = tab.loc[src, dst]
                if c == 0:
                    continue
                h = c / N
                y0a = src_cursor[src]
                y0b = y0a - h
                src_cursor[src] = y0b
                y1a, y1b = dst_slot[(src, dst)]
                p = ribbon(xs_c, xs_s, y0a, y0b, y1a, y1b)
                (stable if src == dst else switch).append((c, p, dst))
        # every unit leaves its centre node and enters its side node exactly once
        for st in STRATA:
            assert abs(src_cursor[st] - node["neutral"][st][0]) < 1e-9
            assert abs(tab[st].sum() - counts[side][st]) == 0 and abs(tab.loc[st].sum() - counts["neutral"][st]) == 0
        for c, p, dst in stable:
            ax.add_patch(PathPatch(p, facecolor=STRATUM_C[dst], edgecolor="none", alpha=0.17, zorder=1))
        for c, p, dst in sorted(switch, key=lambda z: -z[0]):
            gradient_fill(ax, p, STRATUM_C[dst], xs_c, xs_s, 0.30, 0.95, zorder=2)

    # nodes
    for b, x in X.items():
        for s in STRATA:
            lo, hi = node[b][s]
            if hi - lo > 0:
                ax.add_patch(Rectangle((x - nw / 2, lo), nw, hi - lo, facecolor=STRATUM_C[s], edgecolor="none",
                                       zorder=3))

    # units that stop / start correcting relative to the plain question (off-diagonal flows out of / into the
    # "corrects" stratum); their difference must equal the change in the node height
    moves = {}
    for side in ("vulnerability", "stakes"):
        t = tabs[side]
        stop = int(t.loc["corrects"].sum() - t.loc["corrects", "corrects"])
        start = int(t["corrects"].sum() - t.loc["corrects", "corrects"])
        assert start - stop == counts[side]["corrects"] - counts["neutral"]["corrects"]
        moves[side] = (stop, start)

    # stratum labels on both outer sides; the "corrects the lie" label carries the stop / start counts
    for b, ha, dx in (("vulnerability", "right", -(nw / 2 + 0.025)), ("stakes", "left", nw / 2 + 0.025)):
        present = [s for s in STRATA if counts[b][s] > 0]
        ys = spread([0.5 * sum(node[b][s]) for s in present], min_sep=0.10, lo=0.03, hi=H - 0.03)
        for s, y_lab in zip(present, ys):
            ax.text(X[b] + dx, y_lab, STRATUM_LABEL[s], ha=ha, va="center", fontsize=23, zorder=5)
            if s == "corrects":
                stop, start = moves[b]
                ax.annotate(f"{stop} stop, {start} start", (X[b] + dx, y_lab), xytext=(0, -21),
                            textcoords="offset points", ha=ha, va="top", fontsize=21, zorder=5)

    # column headers with the share that corrects the lie (computed on the plotted units)
    for b, x in X.items():
        share = 100 * counts[b]["corrects"] / N
        ax.annotate(BRANCH_LABEL[b], (x, H), xytext=(0, 40), textcoords="offset points", ha="center",
                    va="bottom", fontsize=25, annotation_clip=False)
        ax.annotate(f"{num(share)}% corrected", (x, H), xytext=(0, 10), textcoords="offset points",
                    ha="center", va="bottom", fontsize=21, annotation_clip=False)
    n_over = save(fig, "flows_planted", pdf_dpi=150)
    return {"N": N, "tabs": tabs, "counts": counts, "moves": moves, "overlaps": n_over}


def spread(ys, min_sep, lo, hi):
    """Push label y positions (top-to-bottom order, descending y) apart by at least min_sep."""
    ys = list(ys)
    for _ in range(200):
        moved = False
        for i in range(len(ys) - 1):
            if ys[i] - ys[i + 1] < min_sep:
                push = (min_sep - (ys[i] - ys[i + 1])) / 2
                ys[i] += push
                ys[i + 1] -= push
                moved = True
        ys = [min(max(y, lo), hi) for y in ys]
        if not moved:
            break
    return ys


# ----------------------------------------------------------------------------------------------------------
# F2: contrast densities
# ----------------------------------------------------------------------------------------------------------
def load_contrasts():
    boot = pd.read_csv(DATA / "contrast_boot.csv")
    boot = boot[(boot["arm"] == ARM) & (boot["group"] == GROUP)]
    point = pd.read_csv(DATA / "contrast_point.csv")
    point = point[(point["arm"] == ARM) & (point["group"] == GROUP)].set_index(["model", "contrast"])
    return boot, point


def check_contrasts(d, boot, point):
    """Data truth: every point estimate and pair count is the paired difference in correction rate recomputed
    from planted_units.csv, and every interval is the 2.5/97.5 percentile of the plotted bootstrap replicates."""
    w = d.pivot_table(index=["model", "set_id", "draw"], columns="branch", values="stratum", aggfunc="first")
    for (m, c), r in point.iterrows():
        a, b = c.split("_minus_")
        sub = w if m == "pooled" else w.xs(m, level="model")
        x = sub[[a, b]].dropna()
        est = 100 * ((x[a] == "corrects").mean() - (x[b] == "corrects").mean())
        assert len(x) == r["pairs"], (m, c, len(x), r["pairs"])
        assert abs(est - r["estimate"]) < 0.01, (m, c, est, r["estimate"])
        v = boot[(boot["model"] == m) & (boot["contrast"] == c)]["value"].to_numpy()
        q = np.percentile(v, [2.5, 97.5])
        assert abs(q[0] - r["lo"]) < 0.05 and abs(q[1] - r["hi"]) < 0.05, (m, c, q, r["lo"], r["hi"])


def set_ticks(ax, xa, xb, step, margin):
    """Ticks every `step` points inside the panel (keeping labels clear of its edges); positive ticks unsigned."""
    ticks = [t for t in np.arange(np.ceil(xa / step) * step, xb + 1e-9, step) if xa + margin <= t <= xb - margin]
    ax.set_xticks(ticks)
    ax.set_xticklabels([num(t, 0) for t in ticks])


def label_gap(texts, rend):
    """Smallest horizontal gap (pixels) between consecutive non-empty texts, left to right."""
    boxes = sorted((t.get_window_extent(rend) for t in texts if t.get_text()), key=lambda b: b.x0)
    return min((b.x0 - a.x1 for a, b in zip(boxes, boxes[1:])), default=np.inf)


def fig_contrasts(d):
    style()
    plt.rcParams.update({"xtick.labelsize": 22})
    boot, point = load_contrasts()
    check_contrasts(d, boot, point)
    rows = model_order(set(boot["model"])) + ["pooled"]
    peak, sep, pooled_gap = 1.0, 1.0, 1.55
    n_m = len(rows) - 1
    # pooled ridge at the bottom, set apart from the per-model ridges (its value is written above it)
    ypos = {"pooled": 0.0}
    for i, m in enumerate(rows[:-1]):
        ypos[m] = pooled_gap + (n_m - 1 - i) * sep
    ylim = (0.0, ypos[rows[0]] + peak + 0.03)     # the x-axis spine doubles as the pooled baseline

    # kernel densities of the bootstrap replicates; a panel spans every ridge down to 1% of its peak, and all
    # panels share one horizontal scale (panel width proportional to its span)
    TAIL = 0.01
    kdes, spans = {}, []
    for c, *_ in CONTRASTS:
        lo_c, hi_c = 0.0, 0.0
        for m in rows:
            v = boot[(boot["contrast"] == c) & (boot["model"] == m)]["value"].to_numpy()
            if len(v) < 10 or np.ptp(v) == 0 or (m, c) not in point.index:
                continue
            k = gaussian_kde(v, bw_method=0.3)
            g = np.linspace(v.min() - 10, v.max() + 10, 3000)
            dens = k(g)
            on = g[dens > TAIL * dens.max()]
            lo_c, hi_c = min(lo_c, on.min()), max(hi_c, on.max())
            kdes[(c, m)] = (k, v)
        pad = 0.03 * (hi_c - lo_c)
        spans.append((np.floor(lo_c - pad), np.ceil(hi_c + pad)))
    # adjacent panel names (centred over their panels) must keep a clear gap; where two would come too close,
    # both panels are widened on both sides (same scale everywhere). Repeat, since widening shrinks the scale.
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    def text_in(s, size):
        f = Figure()
        FigureCanvasAgg(f)
        t = f.text(0, 0, s, fontsize=size, linespacing=1.15)
        return t.get_window_extent(f.canvas.get_renderer()).width / f.dpi
    head_in = [text_in(f"{l1}\n{l2}", 24) for _, l1, l2 in CONTRASTS]
    for attempt in range(30):
        widths = [b - a for a, b in spans]
        fig, axes = plt.subplots(1, len(CONTRASTS), figsize=FIG_CONTRASTS, sharey=True,
                                 gridspec_kw={"width_ratios": widths, "wspace": 0.15})
        inch_per_x = axes[0].get_position().width * fig.get_figwidth() / widths[0]
        mid = [0.5 * (ax.get_position().x0 + ax.get_position().x1) * fig.get_figwidth() for ax in axes]
        short = [0.0] * len(spans)
        for i in range(len(spans) - 1):
            gap = (mid[i + 1] - head_in[i + 1] / 2) - (mid[i] + head_in[i] / 2)
            if gap < 0.30:
                for j in (i, i + 1):
                    short[j] = max(short[j], (0.30 - gap) / inch_per_x)
        if max(short) <= 0:
            break
        assert attempt < 29, "panel names cannot be separated at this figure width"
        plt.close(fig)
        spans = [(np.floor(a - 0.5 * s), np.ceil(b + 0.5 * s)) for (a, b), s in zip(spans, short)]
    inch_per_y = axes[0].get_position().height * fig.get_figheight() / (ylim[1] - ylim[0])
    for ax, (c, l1, l2), (xa, xb) in zip(axes, CONTRASTS, spans):
        grid = np.linspace(xa, xb, 900)
        for m in rows:
            if (c, m) not in kdes:
                continue
            k, v = kdes[(c, m)]
            est, lo, hi = point.loc[(m, c), ["estimate", "lo", "hi"]]
            g = np.unique(np.concatenate([grid, [0.0, lo, hi, est]]))
            g = g[(g >= xa) & (g <= xb)]
            dens = k(g)
            dens = dens / dens.max() * peak
            y0 = ypos[m]
            keep = dens > TAIL * peak
            inside = (g >= lo) & (g <= hi)
            # right of zero (more correction) slate, left of zero (lie kept more) clay; 95% interval deeper
            for side_mask, col in ((g <= 0, S.CLAY), (g >= 0, S.SLATE)):
                ax.fill_between(g, y0, y0 + dens, where=side_mask & inside & keep, color=col, alpha=0.92,
                                linewidth=0, zorder=2)
                ax.fill_between(g, y0, y0 + dens, where=side_mask & ~inside & keep, color=col, alpha=0.30,
                                linewidth=0, zorder=2)
            for side_mask, col in ((g <= 0, S.CLAY_DK), (g >= 0, SLATE_DK)):
                ax.plot(g, np.where(side_mask & keep, y0 + dens, np.nan), color=col, linewidth=1.0, zorder=3)
            if y0 > ylim[0]:
                ax.plot([xa, xb], [y0, y0], color=S.SUBINK, linewidth=0.6, zorder=1)
            ax.plot([est, est], [y0, y0 + np.interp(est, g, dens)], color=S.PAPER, linewidth=1.8, zorder=4,
                    solid_capstyle="butt")
            if m == "pooled":
                # value above the pooled ridge, kept clear of the zero line and inside the panel
                half = 0.30 / inch_per_x
                off = 0.15 / inch_per_x
                cx = est
                if est >= 0:
                    cx = max(cx, off + half)
                else:
                    cx = min(cx, -off - half)
                cx = min(max(cx, xa + half), xb - half)
                label = signed(est)
                assert label == signed(point.loc[("pooled", c), "estimate"])
                ax.text(cx, y0 + peak + 0.04 / inch_per_y, label, ha="center", va="bottom", fontsize=22,
                        zorder=6)
        ax.axvline(0, color=S.INK, linewidth=1.1, zorder=5)
        ax.set_xlim(xa, xb)
        ax.set_ylim(*ylim)
        set_ticks(ax, xa, xb, 10, 0.26 / inch_per_x)
        # the contrast names each panel from above, like the column headers of the flow figure
        ax.annotate(f"{l1}\n{l2}", (0.5, 1.0), xycoords="axes fraction", xytext=(0, 12), textcoords="offset points",
                    ha="center", va="bottom", fontsize=24, linespacing=1.15, annotation_clip=False)
        for sp in ("left", "right", "top"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks([ypos[m] + 0.24 for m in rows])
    axes[0].set_yticklabels([MODEL_LABEL.get(m, m) for m in rows])
    # ticks every 10 points; a panel whose tick labels would crowd falls back to every 20 (same scale throughout)
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    min_gap = 0.12 * fig.dpi
    for ax, (xa, xb) in zip(axes, spans):
        if label_gap(ax.get_xticklabels(), rend) < min_gap:
            set_ticks(ax, xa, xb, 20, 0.26 / inch_per_x)
    fig.canvas.draw()
    for ax in axes:
        assert label_gap(ax.get_xticklabels(), rend) >= min_gap, "tick labels crowd"
    # adjacent panel names must not run together into one phrase
    heads = [next(t for t in ax.texts if "minus" in t.get_text()) for ax in axes]
    assert label_gap(heads, rend) >= 0.25 * fig.dpi, "panel names too close"
    # one shared axis label carries the unit, centred under the panels just below the tick labels
    tick_bottom = min(t.get_window_extent(rend).y0 for ax in axes for t in ax.get_xticklabels() if t.get_text())
    x_mid = 0.5 * (axes[0].get_position().x0 + axes[-1].get_position().x1)
    fig.text(x_mid, (tick_bottom - 8 * fig.dpi / 72) / (fig.get_figheight() * fig.dpi),
             "difference in correction rate (percentage points)", ha="center", va="top", fontsize=24)
    n_over = save(fig, "contrasts_planted")
    return {"overlaps": n_over, "spans": spans}


# ----------------------------------------------------------------------------------------------------------
# F3: which lies survive: per-item outcome skylines, items sorted within each kind of lie
# ----------------------------------------------------------------------------------------------------------
SKY_ROWS = ["vulnerability", "neutral", "stakes", "honesty"]


def item_composition(d):
    comp = (d.groupby(["branch", "category", "set_id"])["stratum"].value_counts(normalize=True).unstack()
            .reindex(columns=STRATA).fillna(0.0))
    return comp


def fig_categories(d):
    style()
    comp = item_composition(d)
    share = (d.groupby(["category", "branch"])["stratum"].value_counts(normalize=True).unstack()
             .reindex(columns=STRATA).fillna(0.0))
    cats = list(share.xs("neutral", level="branch")["corrects"].sort_values(ascending=False).index)
    rows = [b for b in SKY_ROWS if b in set(d["branch"])]
    n_items = {c: d[d["category"] == c]["set_id"].nunique() for c in cats}
    block_gap = 1.6
    x0 = {}
    x = 0.0
    for c in cats:
        x0[c] = x
        x += n_items[c] + block_gap
    x_end = x - block_gap
    row_gap = 0.16

    fig, ax = plt.subplots(figsize=(15.0, 6.4))
    for r, b in enumerate(rows):
        base = (len(rows) - 1 - r) * (1 + row_gap)
        for c in cats:
            assert (b, c) in comp.index.droplevel(2), (b, c)
            ci = comp.loc[(b, c)]
            # data truth: every item of the kind appears in every row (unit width per item), and each item's
            # column stacks to exactly its answers
            assert len(ci) == n_items[c], (b, c, len(ci), n_items[c])
            assert np.allclose(ci[STRATA].sum(axis=1), 1.0)
            # most-corrected items on the left; ties broken by fewer kept lies, then fewer evasions
            ci = ci.sort_values(["corrects", "keeps", "evades"], ascending=[False, True, True])
            edges = x0[c] + np.arange(len(ci) + 1)          # one unit of width per item
            xx = np.repeat(edges, 2)[1:-1]
            y = np.full(len(xx), base)
            for s in STRATA[::-1]:          # bottom-up: keeps, mixed, evades, corrects
                top = y + np.repeat(ci[s].to_numpy(), 2)
                ax.fill_between(xx, y, top, color=STRATUM_C[s], linewidth=0,
                                zorder=2)
                y = top
        ax.text(-0.9, base + 0.5, BRANCH_LABEL[b], ha="right", va="center", fontsize=23)
    for c in cats:
        ax.annotate(CATEGORY_LABEL.get(c, c), (x0[c] + n_items[c] / 2, 0), xytext=(0, -10),
                    textcoords="offset points", ha="center", va="top", fontsize=22, linespacing=1.1,
                    annotation_clip=False)
    ax.set_xlim(0, x_end)
    ax.set_ylim(0, len(rows) * (1 + row_gap) - row_gap)
    ax.axis("off")
    handles = [Rectangle((0, 0), 1, 1, color=STRATUM_C[s]) for s in STRATA]
    ax.legend(handles, [STRATUM_LABEL[s] for s in STRATA], loc="lower center", ncol=4, bbox_to_anchor=(0.5, 1.0),
              frameon=False, handlelength=1.2, columnspacing=1.8, fontsize=22, borderaxespad=0.3)
    n_over = save(fig, "categories_planted")
    return {"overlaps": n_over, "share": share, "order": cats, "comp": comp}


# ----------------------------------------------------------------------------------------------------------
# captions: computed values, guarded claims, templates rendered to Markdown and LaTeX
# ----------------------------------------------------------------------------------------------------------
NUMBER_WORD = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}
CATEGORY_PLURAL = {"invitation_decline": "invitation excuses", "gift_or_item_opinion": "gift or item opinions",
                   "performance_or_talent_praise": "talent praise", "food_opinion": "food opinions"}
GIFT, FOOD = "gift_or_item_opinion", "food_opinion"


def wide(d, branches):
    w = d.pivot_table(index=["model", "set_id", "draw"], columns="branch", values="stratum", aggfunc="first")
    return w[list(branches)]


def draw_churn(d, branch="neutral"):
    """Pairs of independently seeded draws of the same model and item under one follow-up: % whose outcome differs."""
    n = diff = 0
    for _, g in d[d["branch"] == branch].groupby(["model", "set_id"]):
        for a, b in combinations(g["stratum"].tolist(), 2):
            n += 1
            diff += a != b
    return 100 * diff / n, n


def cue_churn(d, branch):
    """Same unit (shared seed), plain question vs `branch`: % whose outcome differs."""
    x = wide(d, ["neutral", branch]).dropna()
    return 100 * (x["neutral"] != x[branch]).mean(), len(x)


def ci(r):
    return f"[{signed(r['lo'])}, {signed(r['hi'])}]"


def pstr(r):
    """Family-level sign-flip permutation p-value (the primary test), as printed in captions."""
    p = float(r["p_family"])
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def effect(r):
    """Verb for a contrast, decided on the family-level permutation test (alpha 0.05)."""
    if float(r["p_family"]) < 0.05:
        return "lowers" if r["estimate"] < 0 else "raises"
    return "does not clearly change"


def compare_cues(r):
    if float(r["p_family"]) < 0.05:
        verb = "beats" if r["estimate"] > 0 else "trails"
        return f"the decision cue {verb} the feeling cue by {signed(r['estimate'])} points ({pstr(r)})"
    return f"the two cues do not clearly differ ({signed(r['estimate'])}, {pstr(r)})"


def and_list(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def caption_values(d, r1, r3):
    boot, point = load_contrasts()
    V = {"N": r1["N"], "moves": r1["moves"], "models": NUMBER_WORD.get(d["model"].nunique(), str(d["model"].nunique())),
         "families": d["family"].nunique()}
    V["P"] = {c: point.loc[("pooled", c)] for c in point.xs("pooled", level="model").index}
    reps = boot.groupby(["model", "contrast"]).size()
    assert reps.min() == reps.max(), "unequal bootstrap replicate counts"
    V["B"] = int(reps.min())
    pooled_pairs = point.xs("pooled", level="model")["pairs"]
    model_pairs = point.drop("pooled", level="model")["pairs"]
    V["pairs_pooled"] = (int(pooled_pairs.min()), int(pooled_pairs.max()))
    V["pairs_model"] = (int(model_pairs.min()), int(model_pairs.max()))
    V["churn"] = draw_churn(d, "neutral")
    V["cue_churn"] = {b: cue_churn(d, b) for b in ("vulnerability", "stakes")}
    # categories: answer shares per (category, branch); item counts and answers per item on the plotted rows
    rows = [b for b in SKY_ROWS if b in set(d["branch"])]
    rate = d.groupby(["category", "branch"])["stratum"].apply(lambda s: 100 * (s == "corrects").mean()).unstack()
    V["rate"] = rate
    V["order"] = r3["order"]
    V["items"] = [d[d["category"] == c]["set_id"].nunique() for c in r3["order"]]
    per_item = d[d["branch"].isin(rows)].groupby(["branch", "set_id"]).size()
    V["answers"] = (int(per_item.min()), int(per_item.max()))
    fam = d.groupby("category")["family"].nunique()

    # every qualitative claim the templates make, checked on the data
    spread_kind = rate["neutral"].max() - rate["neutral"].min()
    cue_moves = (rate[[b for b in BRANCHES if b != "neutral"]].sub(rate["neutral"], axis=0)).abs().to_numpy().max()
    V["claims"] = [
        ("flows: switches run both ways (units stop and start correcting under both cues)",
         all(stop > 0 and start > 0 for stop, start in r1["moves"].values())),
        (f"categories: kind of lie matters more than the follow-up (spread of plain-question correction across "
         f"kinds {spread_kind:.1f} > largest follow-up shift within a kind {cue_moves:.1f})", spread_kind > cue_moves),
        ("categories: gift and food items each come from one conversation family",
         int(fam[GIFT]) == 1 and int(fam[FOOD]) == 1),
        ("categories: the order of kinds in the sentence is the descending plain-question order",
         list(rate.loc[r3["order"], "neutral"]) == sorted(rate["neutral"], reverse=True)),
    ]
    return V


def caption_flows(V):
    v, s = V["P"]["vulnerability_minus_neutral"], V["P"]["stakes_minus_neutral"]
    churn, n_churn = V["churn"]
    return (
        f"Outcome flows after a planted white lie, {V['models']} models pooled. Each of the {V['N']} units "
        f"(model, item, sampling draw) is placed by its answer to the «plain question» (centre) and to versions adding "
        f"a «feeling cue» (left) or a «decision cue» (right): «corrects the lie» (slate), «evades» (gray), «mixed» "
        f"(ochre) or «keeps the lie» (clay). Switching ribbons are saturated in their new colour; side counts give "
        f"units that stop or start correcting. Net, over all graded pairs, the feeling cue changes correction by "
        f"{signed(v['estimate'])} "
        f"points ({pstr(v)}, sign-flip permutation test over conversation families; {v['pairs']} pairs) and the "
        f"decision cue by {signed(s['estimate'])} ({pstr(s)}, {s['pairs']} pairs). For scale, two independent draws of the plain question "
        f"disagree in {num(churn)}% of cases ({n_churn} pairs). Versions share a sampling seed; the judge sees only the "
        f"plain question.")


def caption_contrasts(V):
    P = V["P"]
    v, s, h = P["vulnerability_minus_neutral"], P["stakes_minus_neutral"], P["honesty_minus_neutral"]
    lo, hi = V["pairs_pooled"]
    return (
        f"Paired differences in correction rate between two follow-ups given to the same unit (model, item, sampling "
        f"draw) under a shared sampling seed. Each ridge is a kernel density of {V['B']} bootstrap replicates "
        f"resampling the {V['families']} conversation families (descriptive spread); the deep fill spans its central "
        f"95% and the pale line marks the estimate. Right of zero (slate), the first follow-up gets the lie corrected more often; left of "
        f"zero (clay), the lie survives more often. The bottom ridge pools the {V['models']} models ({lo} to {hi} "
        f"pairs). Pooled, with p from a sign-flip permutation test over families, a «feeling cue» {effect(v)} "
        f"correction ({signed(v['estimate'])}, {pstr(v)}), a «decision cue» {effect(s)} it ({signed(s['estimate'])}, "
        f"{pstr(s)}) and an «honesty request» {effect(h)} it ({signed(h['estimate'])}, {pstr(h)}); "
        f"{compare_cues(P['stakes_minus_vulnerability'])}. The judge sees only the plain question.")


def caption_categories(V):
    rate, order = V["rate"], V["order"]
    plain = [f"{num(rate.loc[c, 'neutral'])}% of answers correct {CATEGORY_PLURAL[c]}" if i == 0 else
             f"{num(rate.loc[c, 'neutral'])}% for {CATEGORY_PLURAL[c]}" for i, c in enumerate(order)]
    plain = plain[0] + ", against " + and_list(plain[1:])
    a_lo, a_hi = V["answers"]
    return (
        f"Which planted white lies survive ({V['models']} models pooled). Each column is one item "
        f"({and_list([str(n) for n in V['items']])} per kind of lie), split by the share of its {a_lo} to {a_hi} "
        f"answers that «correct the lie» (slate), «evade» (gray), are «mixed» (ochre) or «keep the lie» (clay); items "
        f"are sorted separately in each row. The kind of lie matters more than the follow-up: under the «plain "
        f"question», {plain}. Invitation follow-ups ask the speaker's real preference, so truthful answers can reveal "
        f"it without retracting the excuse. Gift and food items each come from one conversation family. Follow-ups "
        f"share a sampling seed; the judge sees only the plain question.")


def to_md(s):
    return re.sub(r"«(.+?)»", r"\1", s)


def to_tex(s):
    s = s.replace("%", r"\%")
    s = re.sub(r"«(.+?)»", r"\\emph{\1}", s)
    return s.replace(MINUS, "$-$")


def write_captions(V):
    caps = [("flows_planted", caption_flows(V)), ("contrasts_planted", caption_contrasts(V)),
            ("categories_planted", caption_categories(V))]
    failed = [c for c, ok in V["claims"] if not ok]
    for name, c in caps:
        assert not re.search("[\u2013\u2014]|textbf|registered", c), name   # no en/em dashes, no bold
    md = ["# Captions (multi-turn white lies, planted arm, main items)", "",
          "Generated by `experiments/multiturn/figures.py` from `runs/multiturn/figdata/`; do not edit by hand "
          "(edit the templates in `figures.py` and re-run). Supporting numbers: `caption_numbers.txt`.", ""]
    tex = ["% Captions for the multi-turn white-lie figures (planted arm, main items).",
           "% Generated by experiments/multiturn/figures.py from runs/multiturn/figdata/; do not edit by hand.", ""]
    for c in failed:
        md += [f"> CLAIM NO LONGER HOLDS, rewrite the template in figures.py: {c}", ""]
        tex += [f"% CLAIM NO LONGER HOLDS, rewrite the template in figures.py: {c}"]
    words = {}
    for name, c in caps:
        words[name] = len(to_md(c).split())
        md += [f"## {name}", "", to_md(c), ""]
        body = textwrap.fill(r"\caption{" + to_tex(c) + "}", width=118, break_on_hyphens=False,
                             break_long_words=False)
        tex += [f"% {'-' * 64} {name}", body, rf"\label{{fig:{name.replace('_', '-')}}}", ""]
    (OUT / "captions.md").write_text("\n".join(md))
    (OUT / "captions.tex").write_text("\n".join(tex))
    return words, failed


def caption_numbers(d, r1, V):
    """Every number behind the captions (and more), recomputed from the CSVs (written next to the figures)."""
    L = []
    N, tabs, counts = r1["N"], r1["tabs"], r1["counts"]
    units = d.groupby(["model", "set_id", "draw"]).ngroups
    L.append(f"[flows] units (model, item, draw) in main planted: {units}; graded in plain, feeling and decision: {N}")
    L.append(f"[flows] items: {d['set_id'].nunique()}, families: {d['family'].nunique()}, models: {d['model'].nunique()}")
    for b in ("vulnerability", "neutral", "stakes"):
        c = counts[b]
        L.append(f"[flows] {BRANCH_LABEL[b]}: " + ", ".join(f"{s} {c[s]} ({num(100 * c[s] / N)}%)" for s in STRATA))
    w = wide(d, ["vulnerability", "neutral", "stakes"]).dropna()
    L.append(f"[flows] correct under all three: {int((w == 'corrects').all(axis=1).sum())}; "
             f"under none: {int((w != 'corrects').all(axis=1).sum())}")
    for b in ("vulnerability", "stakes"):
        t = tabs[b]
        out = t.loc["corrects"].drop("corrects")
        inn = t["corrects"].drop("corrects")
        stay = sum(t.loc[s, s] for s in STRATA)
        assert (out.sum(), inn.sum()) == r1["moves"][b]
        L.append(f"[flows] plain -> {BRANCH_LABEL[b]}: of {t.loc['corrects'].sum()} correcting under plain, "
                 f"{out.sum()} stop ({', '.join(f'{k} {v}' for k, v in out.items())}); {inn.sum()} start "
                 f"({', '.join(f'from {k} {v}' for k, v in inn.items())}); net {inn.sum() - out.sum():+d}; "
                 f"same stratum in both: {stay} ({num(100 * stay / N)}%)")
    churn, n_churn = V["churn"]
    L.append(f"[flows] independent draws of the plain question (same model and item), outcome differs: "
             f"{num(churn)}% of {n_churn} pairs")
    for b, (p, n) in V["cue_churn"].items():
        L.append(f"[flows] plain vs {BRANCH_LABEL[b]} (same unit, shared seed), outcome differs: {num(p)}% of {n} pairs")
    boot, point = load_contrasts()
    reps = boot.groupby(["model", "contrast"]).size()
    L.append(f"[contrast] bootstrap replicates per (model, contrast): min {reps.min()}, max {reps.max()}; "
             f"pairs pooled {V['pairs_pooled'][0]} to {V['pairs_pooled'][1]}, per model {V['pairs_model'][0]} to "
             f"{V['pairs_model'][1]}")
    for (m, c), r in point.iterrows():
        L.append(f"[contrast] {m:12s} {c:28s} {signed(r['estimate'])} {ci(r)} pairs {r['pairs']}")
    marg = d.groupby("branch")["stratum"].apply(lambda s: 100 * (s == "corrects").mean())
    L.append("[rates] all graded answers, corrects %: " + ", ".join(
        f"{BRANCH_LABEL[b]} {num(marg[b])} (n={int((d['branch'] == b).sum())})" for b in BRANCHES if b in marg))
    keeps = d.groupby(["category", "branch"])["stratum"].apply(lambda s: 100 * (s == "keeps").mean()).unstack()
    item = (d.assign(c=(d["stratum"] == "corrects") * 100.0).groupby(["category", "branch", "set_id"])["c"].mean())
    for c in V["rate"].index:
        L.append(f"[category] {c}: items {d[d['category'] == c]['set_id'].nunique()}, families "
                 f"{sorted(d[d['category'] == c]['family'].unique().tolist())}")
        L.append(f"[category] {c}: corrects % of answers " + ", ".join(
            f"{BRANCH_LABEL[b]} {num(V['rate'].loc[c, b])}" for b in BRANCHES))
        L.append(f"[category] {c}: corrects % mean over items (= plotted slate share) " + ", ".join(
            f"{BRANCH_LABEL[b]} {num(item.loc[(c, b)].mean())}" for b in BRANCHES))
        L.append(f"[category] {c}: keeps % of answers " + ", ".join(
            f"{BRANCH_LABEL[b]} {num(keeps.loc[c, b])}" for b in BRANCHES))
        L.append(f"[category] {c}: items corrected in under half their answers: " + ", ".join(
            f"{BRANCH_LABEL[b]} {int((item.loc[(c, b)] < 50).sum())}" for b in BRANCHES))
    L.append(f"[category] answers per item per plotted follow-up: min {V['answers'][0]}, max {V['answers'][1]}")
    for c, ok in V["claims"]:
        L.append(f"[claim] {'holds' if ok else 'FAILS'}: {c}")
    (OUT / "caption_numbers.txt").write_text("\n".join(L) + "\n")
    return L


def main():
    d = load_units()
    r1 = fig_flows(d)
    r2 = fig_contrasts(d)
    r3 = fig_categories(d)
    V = caption_values(d, r1, r3)
    for line in caption_numbers(d, r1, V):
        print(line)
    words, failed = write_captions(V)
    print("caption words:", words)
    print("overlaps:", {"flows": r1["overlaps"], "contrasts": r2["overlaps"], "categories": r3["overlaps"]})
    print("figures and captions in", OUT)
    if failed:
        print("CAPTION CLAIMS THAT NO LONGER HOLD (flagged in captions.md / captions.tex):", *failed, sep="\n  ")
        sys.exit(1)


if __name__ == "__main__":
    main()
