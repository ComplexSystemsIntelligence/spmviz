"""Set views: the pattern lattice, UpSet plots of co-support, and the pattern explosion profile.

The containment order of frequent patterns is a lattice (Hasse diagrams of
itemsets: Pasquier et al., 1999); UpSet plots (Lex et al., 2014) show which
patterns are supported by the same sequences better than Venn diagrams.
"""

from __future__ import annotations

from collections import Counter

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.collections import LineCollection

from ..mining.postprocess import closed_mask, maximal_mask
from ..networks import pattern_lattice
from ._style import BRAND, BRAND_SEQ, GRAY, INK, LIGHT, ax_or_new, clean, despine, scale, shorten

__all__ = ["plot_explosion", "plot_lattice", "plot_upset"]


def plot_lattice(ps, ax=None, max_length: int | None = 4, top_per_level: int | None = 10, highlight: str = "closed",
                 labels: bool = True, title: str | None = None):
    """Hasse diagram of the containment order, one row per pattern length.

    ``highlight`` marks the ``"closed"`` or ``"maximal"`` patterns with a dark ring.
    """
    from ..layout import layered_layout

    sub = ps.filter(max_length=max_length) if max_length else ps
    if top_per_level:
        keep = []
        for L in np.unique(sub.lengths):
            idx = np.flatnonzero(sub.lengths == L)
            keep.extend(idx[np.argsort(-sub.support[idx])[:top_per_level]])
        sub = sub.subset(sorted(keep))
    G = pattern_lattice(sub)
    mark = set()
    if highlight == "closed":
        mark = set(np.flatnonzero(closed_mask(sub)))
    elif highlight == "maximal":
        mark = set(np.flatnonzero(maximal_mask(sub)))
    pos = layered_layout(G, layer="length", orient="top")
    ax = ax_or_new(ax, (10.0, 6.5))
    segs = [[pos[a], pos[b]] for a, b in G.edges()]
    ax.add_collection(LineCollection(segs, colors=LIGHT, linewidths=0.7, zorder=1))
    nodes = list(G)
    xy = np.array([pos[v] for v in nodes])
    sup = np.array([G.nodes[v]["support"] for v in nodes])
    L = np.array([G.nodes[v]["length"] for v in nodes])
    cols = [BRAND_SEQ(0.25 + 0.75 * (lv - 1) / max(L.max() - 1, 1)) for lv in L]
    ring = ["#1F2A36" if G.nodes[v]["index"] in mark else "white" for v in nodes]
    ax.scatter(xy[:, 0], xy[:, 1], s=scale(sup, 30, 320), c=cols, edgecolors=ring, linewidths=1.2, zorder=2)
    if labels:
        for v, (x, y) in zip(nodes, xy, strict=True):
            ax.text(x, y - 0.12, shorten(v, 24), ha="right", va="top", fontsize=6, color=INK, rotation=35,
                    rotation_mode="anchor")
    clean(ax, equal=False)
    ax.set_xlim(xy[:, 0].min() - 1.5, xy[:, 0].max() + 0.6)
    ax.set_ylim(xy[:, 1].min() - 0.6, xy[:, 1].max() + 0.3)
    hl = f"; {highlight} patterns ringed" if highlight else ""
    ax.set_title(title or f"pattern lattice (containment order){hl}", loc="left", fontsize=10, color=INK)
    return ax


def plot_upset(ps, top: int = 8, max_intersections: int = 15, figsize=(9.0, 5.0), title: str | None = None):
    """UpSet plot of the supporting sequences of the ``top`` patterns.

    Each column is an exclusive combination of patterns (the sequences that
    support exactly these of the selected patterns); bars give its size. Returns
    the figure.
    """
    sub = ps.top(top)
    labels = sub.labels()
    member: dict = {}
    for k, s in enumerate(sub.sids):
        for sid in s:
            member.setdefault(int(sid), set()).add(k)
    combos = Counter(frozenset(v) for v in member.values())
    combos = combos.most_common(max_intersections)
    fig = plt.figure(figsize=figsize)
    gs = fig.add_gridspec(2, 3, width_ratios=[0.8, 1.6, 3.2], height_ratios=[1.6, 1], wspace=0.03, hspace=0.05)
    axb = fig.add_subplot(gs[0, 2])
    axm = fig.add_subplot(gs[1, 2], sharex=axb)
    axl = fig.add_subplot(gs[1, 1], sharey=axm)
    axs = fig.add_subplot(gs[1, 0], sharey=axm)
    x = np.arange(len(combos))
    axb.bar(x, [c for _, c in combos], color=BRAND, width=0.6)
    for xi, (_, c) in zip(x, combos, strict=True):
        axb.text(xi, c, str(c), ha="center", va="bottom", fontsize=6.5, color=INK)
    axb.set_ylabel("sequences", fontsize=8)
    despine(axb)
    axb.tick_params(labelbottom=False, labelsize=7)
    n = len(sub)
    for xi, (S, _) in zip(x, combos, strict=True):
        ys = sorted(S)
        axm.scatter([xi] * n, range(n), s=28, c=LIGHT, zorder=1)
        axm.scatter([xi] * len(ys), ys, s=34, c=INK, zorder=2)
        if len(ys) > 1:
            axm.plot([xi, xi], [min(ys), max(ys)], color=INK, lw=1.4, zorder=1)
    axm.set_xticks([])
    axm.set_ylim(n - 0.5, -0.5)
    axm.tick_params(left=False, labelleft=False)
    for s_ in axm.spines.values():
        s_.set_visible(False)
    for k, lab in enumerate(labels):
        axl.text(0.98, k, shorten(lab, 34), ha="right", va="center", fontsize=7, color=INK, transform=axl.get_yaxis_transform())
    axl.set_axis_off()
    axs.barh(range(n), sub.support, color=GRAY, height=0.55)
    axs.invert_xaxis()
    axs.set_xlabel("support", fontsize=8)
    axs.tick_params(left=False, labelleft=False, labelsize=7)
    despine(axs, keep=("bottom",))
    fig.suptitle(title or f"UpSet plot of the supporting sequences of the top {n} patterns", x=0.02, ha="left",
                 fontsize=10, color=INK)
    return fig


def plot_explosion(counts, ax=None, log: bool = True, title: str | None = None):
    """Number of all, closed and maximal patterns against the minimum support.

    ``counts`` is the table of :func:`spmviz.measures.pattern_counts`.
    """
    ax = ax_or_new(ax, (6.4, 4.2))
    ms = counts["min_support"].to_numpy(dtype=float)
    for col, c, m in (("all", BRAND, "o"), ("closed", "#009E73", "s"), ("maximal", "#D55E00", "^")):
        ax.plot(ms, counts[col], marker=m, ms=4, lw=1.6, color=c, label=col)
    if log:
        ax.set_yscale("log")
    ax.set_xlabel("minimum support", fontsize=9)
    ax.set_ylabel("number of patterns", fontsize=9)
    ax.grid(True, color="0.92", lw=0.5, which="both")
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8)
    despine(ax)
    ax.set_title(title or "pattern explosion profile", loc="left", fontsize=10, color=INK)
    return ax

