"""Pattern lists as glyph tables, and the prediction fan of an unfinished sequence."""

from __future__ import annotations

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from ..predict import match_context, predict_next
from ._style import BRAND, GRAY, INK, LIGHT, OTHER, ax_or_new, clean, db_colors, despine, shorten, text_color

__all__ = ["plot_patterns", "plot_prediction"]


def _glyph(ax, x, y, text, color, w=0.9, h=0.62, fs=7):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=color, ec="none"))
    ax.text(x, y, shorten(str(text), 9), ha="center", va="center", fontsize=fs, color=text_color(color))


def plot_patterns(ps, top: int = 20, by: str = "support", measures=("rel_support", "confidence"), figsize=None,
                  title: str | None = None):
    """Glyph table of the best patterns: events as colored tiles, measures as bars.

    Itemsets are drawn as stacked tiles. Returns the figure.
    """
    sub = ps.top(top, by)
    db = sub.db
    cols = db_colors(db, top=20) if db is not None else {}
    lab = (lambda i: db.label(i)) if db is not None else str
    maxsize = max((len(p) for p in sub.patterns), default=1)
    fig = plt.figure(figsize=figsize or (2.2 + 1.05 * maxsize + 2.2 * len(measures), 0.36 * len(sub) + 1.2))
    gs = fig.add_gridspec(1, 1 + len(measures), width_ratios=[1.05 * maxsize] + [2.0] * len(measures), wspace=0.05)
    ax = fig.add_subplot(gs[0])
    df = sub.measures()
    for r, p in enumerate(sub.patterns):
        for j, e in enumerate(p):
            n = len(e)
            for q, it in enumerate(e):
                hh = 0.62 / n
                _glyph(ax, j, r - 0.31 + hh * (q + 0.5), lab(it), cols.get(lab(it), OTHER), h=hh * 0.92, fs=6.5 if n > 1 else 7)
            if j < len(p) - 1:
                ax.annotate("", (j + 0.55, r), (j + 0.45, r), arrowprops={"arrowstyle": "-|>", "color": GRAY, "lw": 0.8})
    ax.set_xlim(-0.6, maxsize - 0.4)
    ax.set_ylim(len(sub) - 0.5, -0.5)
    clean(ax, equal=False)
    ax.set_title(title or f"top {len(sub)} patterns by {by.replace('_', ' ')}", loc="left", fontsize=10, color=INK)
    for m, name in enumerate(measures):
        axm = fig.add_subplot(gs[m + 1], sharey=ax)
        v = df[name].to_numpy(dtype=float)
        axm.barh(range(len(sub)), v, color=BRAND if m == 0 else "#009E73", height=0.55)
        for r, x in enumerate(v):
            axm.text(x, r, f" {x:.2f}" if x < 10 else f" {x:.0f}", va="center", fontsize=6.5, color=INK)
        axm.set_xlim(0, np.nanmax(v) * 1.3 if np.isfinite(np.nanmax(v)) and np.nanmax(v) > 0 else 1)
        axm.set_title(name.replace("_", " "), fontsize=8, color=INK)
        axm.tick_params(labelleft=False, left=False, labelsize=6.5)
        despine(axm, keep=("bottom",))
    return fig


def plot_prediction(ps, observed, k: int = 6, ax=None, title: str | None = None):
    """Prediction fan: the observed events, the matched frequent context, and the ranked continuations.

    Arrow width and the bar next to each candidate are its confidence.
    """
    db = ps.db
    obs = db.pattern(observed)
    j = match_context(ps, obs)
    pred = predict_next(ps, obs, k)
    cols = db_colors(db, top=20)
    lab = db.label
    ax = ax_or_new(ax, (9.0, 4.6))
    m = len(obs)
    ctx_len = len(ps.patterns[j]) if j >= 0 else 0
    for x, e in enumerate(obs):
        it = e[0]
        in_ctx = x >= m - ctx_len
        _glyph(ax, x, 0, lab(it), cols.get(lab(it), OTHER) if in_ctx else LIGHT, w=0.86, h=0.55)
        if x < m - 1:
            ax.annotate("", (x + 0.55, 0), (x + 0.45, 0), arrowprops={"arrowstyle": "-|>", "color": GRAY})
    if ctx_len:
        ax.plot([m - ctx_len - 0.48, m - 0.52], [-0.45, -0.45], color=BRAND, lw=2)
        ax.text(m - ctx_len / 2 - 0.5, -0.62, f"matched context (support {ps.support[j]})", ha="center", va="top",
                fontsize=7, color=BRAND)
    n = len(pred)
    for r, row in pred.iterrows():
        y = (n - 1) / 2 - r
        y *= 0.8
        ax.add_patch(FancyArrowPatch((m - 0.5, 0), (m + 1.0, y), connectionstyle="arc3,rad=0.0", arrowstyle="-|>",
                                     mutation_scale=8, lw=0.6 + 6 * row["probability"], color=BRAND, alpha=0.55))
        _glyph(ax, m + 1.5, y, row["next"], cols.get(row["next"], OTHER), w=0.86, h=0.5)
        ax.barh(y, row["probability"] * 1.6, left=m + 2.05, height=0.32, color=BRAND, alpha=0.8)
        ax.text(m + 2.1 + row["probability"] * 1.6, y, f" {row['probability']:.2f} ({row['support']})",
                va="center", fontsize=7, color=INK)
    ax.set_xlim(-0.7, m + 4.6)
    ax.set_ylim(-max(n, 2) * 0.5 - 0.4, max(n, 2) * 0.5 + 0.3)
    clean(ax, equal=False)
    ax.set_title(title or "what comes next? (confidence of the extensions of the longest matching frequent sequence)",
                 loc="left", fontsize=10, color=INK)
    return ax
