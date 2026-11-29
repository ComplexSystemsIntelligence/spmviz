"""Tree views: prefix trees, sunbursts, icicles, word trees, entropy and contrast trees.

Aggregating sequences by their common prefixes is the oldest overview of event
sequences: LifeFlow (Wongsuphasawat et al., 2011) and CoreFlow (Liu et al.,
2017) draw icicles, the sequences sunburst (Rodden, 2014) a radial icicle, word
trees and double trees (Wattenberg & Viégas, 2008; Culy & Lyding, 2010) the
contexts of a pivot. A tree may also be built from mined patterns (the
extension network), which keeps gapped regularities that raw prefixes miss.
"""

from __future__ import annotations

import matplotlib.colors as mcolors
import numpy as np
from matplotlib.patches import FancyBboxPatch, PathPatch, Rectangle, Wedge
from matplotlib.path import Path

from ..networks import ROOT, extension_network, prefix_tree
from ..patterns import PatternSet
from ._style import (
    BRAND,
    DIVERGING,
    ENTROPY,
    GRAY,
    INK,
    OTHER,
    ax_or_new,
    clean,
    db_colors,
    despine,
    item_colors,
    legend_patches,
    scale,
    shorten,
    text_color,
)

__all__ = [
    "plot_double_tree",
    "plot_icicle",
    "plot_prefix_tree",
    "plot_sunburst",
    "tree_data",
]


def _prune_children(G, k):
    """Keep the ``k`` most frequent children of every node (and their subtrees)."""
    import networkx as nx

    keep = {ROOT}
    stack = [ROOT]
    while stack:
        v = stack.pop()
        kids = sorted(G.successors(v), key=lambda u: -G.nodes[u]["count"])[:k]
        keep.update(kids)
        stack.extend(kids)
    H = G.subgraph(keep).copy()
    return H if isinstance(H, nx.DiGraph) else nx.DiGraph(H)


def tree_data(obj, max_depth: int | None = 4, min_count: int = 1, anchor=None, groups=None, positive=None,
              max_children: int | None = None):
    """The tree behind the tree views: a prefix tree of a database or the pattern tree of a pattern set.

    ``min_count`` drops nodes passed by fewer sequences (for a pattern set: patterns
    with a lower absolute support); ``max_children`` keeps only the most frequent
    children of every node, which tames wide trees. With ``groups`` (attribute name
    or labels) every node also gets the counts of the positive group and of the rest
    and their ``log2_ratio`` (contrast trees).
    """
    if isinstance(obj, PatternSet):
        ps = obj if max_depth is None else obj.filter(max_length=max_depth)
        if min_count > 1:
            ps = ps.filter(mask=ps.support >= min_count)
        G = extension_network(ps, root=True)
        for v, d in G.nodes(data=True):
            d["count"] = d["support"]
            d["item"] = d["added"] if v != ROOT else ROOT
            d["depth"] = d["length"]
            d["path"] = d["label"] if v != ROOT else ""
            d.setdefault("n_end", 0)
        if groups is not None:
            raise ValueError("contrast trees are built from a database (pass ps.db)")
        return G if max_children is None else _prune_children(G, max_children)
    db = obj
    G = prefix_tree(db, max_depth, min_count, anchor)
    if max_children is not None:
        G = _prune_children(G, max_children)
    if groups is not None:
        lab = np.asarray(db.attributes[groups]) if isinstance(groups, str) else np.asarray(groups)
        pos = lab[0] if positive is None else positive
        gp = prefix_tree(db.subset(np.flatnonzero(lab == pos)), max_depth, 1, anchor)
        gn = prefix_tree(db.subset(np.flatnonzero(lab != pos)), max_depth, 1, anchor)
        n1, n0 = (lab == pos).sum(), (lab != pos).sum()
        for v, d in G.nodes(data=True):
            a = gp.nodes[v]["count"] if v in gp else 0
            b = gn.nodes[v]["count"] if v in gn else 0
            d["count_pos"], d["count_neg"] = a, b
            d["log2_ratio"] = float(np.log2(((a + 0.5) / (n1 + 1)) / ((b + 0.5) / (n0 + 1))))
        G.graph["positive"] = pos
    return G


def _node_colors(G, color_by, db=None, top=14, vmax_contrast=None):
    nodes = list(G)
    if color_by == "item":
        items = [G.nodes[v]["item"] for v in nodes if v != ROOT]
        if db is not None:
            cm = db_colors(db, top=top)
            for it in items:
                cm.setdefault(it, OTHER)
        else:
            cnt = {}
            for v in nodes:
                if v != ROOT:
                    cnt[G.nodes[v]["item"]] = cnt.get(G.nodes[v]["item"], 0) + G.nodes[v]["count"]
            cm = item_colors(sorted(cnt, key=lambda k: -cnt[k]), top=top)
        return {v: (cm.get(G.nodes[v]["item"], OTHER) if v != ROOT else "#FFFFFF") for v in nodes}, cm, None
    if color_by == "entropy":
        H = {v: G.nodes[v].get("entropy", 0.0) for v in nodes}
        hmax = max(max(H.values()), 1e-9)
        return {v: mcolors.to_hex(ENTROPY(H[v] / hmax)) for v in nodes}, None, ("entropy (bits)", ENTROPY, 0, hmax)
    if color_by == "contrast":
        r = {v: G.nodes[v].get("log2_ratio", 0.0) for v in nodes}
        m = vmax_contrast or max(max(abs(x) for x in r.values()), 1e-9)
        return ({v: mcolors.to_hex(DIVERGING(0.5 + 0.5 * np.clip(r[v] / m, -1, 1))) for v in nodes}, None,
                (f"log2 ratio ({G.graph.get('positive')} vs rest)", DIVERGING, -m, m))
    raise ValueError("color_by must be 'item', 'entropy' or 'contrast'")


def _colorbar(ax, spec):
    import matplotlib as mpl

    label, cmap, lo, hi = spec
    sm = mpl.cm.ScalarMappable(cmap=cmap, norm=mpl.colors.Normalize(lo, hi))
    cb = ax.figure.colorbar(sm, ax=ax, fraction=0.035, pad=0.02)
    cb.set_label(label, fontsize=8)
    cb.ax.tick_params(labelsize=7)
    cb.outline.set_visible(False)


def plot_prefix_tree(
    obj,
    ax=None,
    max_depth: int | None = 4,
    min_count: int = 1,
    anchor=None,
    color_by: str = "item",
    groups=None,
    positive=None,
    orient: str = "left",
    labels: bool = True,
    top: int = 14,
    width: tuple = (0.4, 9.0),
    max_children: int | None = None,
    title: str | None = None,
):
    """Node-link prefix tree with edges as wide as the number of sequences passing.

    Parameters
    ----------
    obj : SequenceDatabase or PatternSet
        Raw prefixes of a database or the pattern tree of mined patterns.
    color_by : {"item", "entropy", "contrast"}
        Item colors; continuation entropy of the node (green = predictable next
        event, vermilion = branching point; *entropy tree*); or the log-ratio of
        two groups (``groups=``; *contrast tree*).
    orient : {"left", "top"}
    min_count, max_children : int, optional
        Drop rare nodes; keep only the most frequent children of every node.

    Returns
    -------
    matplotlib.axes.Axes
    """
    from ..layout import tree_layout

    G = tree_data(obj, max_depth, min_count, anchor, groups, positive, max_children)
    db = obj.db if isinstance(obj, PatternSet) else obj
    pos = tree_layout(G, root=ROOT, weight="count", orient=orient)
    ax = ax_or_new(ax, (8.0, 6.0))
    cols, cmap_items, cbar = _node_colors(G, color_by, db, top)
    n0 = max(G.nodes[ROOT]["count"], 1)
    for a, b in G.edges():
        c = G.nodes[b]["count"]
        lw = width[0] + (width[1] - width[0]) * c / n0
        (x0, y0), (x1, y1) = pos[a], pos[b]
        if orient == "left":
            verts = [(x0, y0), ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), (x1, y1)]
        else:
            verts = [(x0, y0), (x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), (x1, y1)]
        ax.add_patch(PathPatch(Path(verts, [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4]),
                               fc="none", ec=cols[b], lw=lw, alpha=0.75, capstyle="round", zorder=1))
    xy = np.array([pos[v] for v in G])
    cnt = np.array([G.nodes[v]["count"] for v in G])
    ax.scatter(xy[:, 0], xy[:, 1], s=scale(np.sqrt(cnt), 12, 160), c=[cols[v] for v in G],
               edgecolors=INK, linewidths=0.3, zorder=2)
    if labels:
        for v in G:
            if v == ROOT:
                continue
            d = G.nodes[v]
            x, y = pos[v]
            ax.annotate(f"{shorten(str(d['item']), 16)} ({d['count']})", (x, y), xytext=(4, 2),
                        textcoords="offset points", fontsize=7, color=INK, zorder=3)
    ax.annotate(f"all ({n0})", pos[ROOT], xytext=(-4, 4), textcoords="offset points", ha="right", fontsize=7, color=GRAY)
    pad = 0.05
    ax.set_xlim(xy[:, 0].min() - pad, xy[:, 0].max() + 0.12 * np.ptp(xy[:, 0]) + pad)
    ax.set_ylim(xy[:, 1].min() - pad, xy[:, 1].max() + pad)
    clean(ax, equal=False)
    if cbar:
        _colorbar(ax, cbar)
    elif cmap_items:
        shown = {G.nodes[v]["item"] for v in G if v != ROOT}
        legend_patches({k: c for k, c in cmap_items.items() if c != OTHER and k in shown}, ax, max_items=top)
    if title:
        ax.set_title(title, loc="left", fontsize=10, color=INK)
    return ax


def plot_sunburst(
    obj,
    ax=None,
    max_depth: int | None = 4,
    min_count: int = 1,
    min_angle: float = 6.0,
    color_by: str = "item",
    groups=None,
    positive=None,
    anchor=None,
    top: int = 14,
    ring_width: float = 1.0,
    hole: float = 0.9,
    max_children: int | None = None,
    title: str | None = None,
    center_text: str | None = None,
):
    """Sequences sunburst: depth on rings, angle proportional to the number of sequences.

    The white part of a ring below a wedge is the share of sequences that end
    there. ``color_by`` as in :func:`plot_prefix_tree`.
    """
    G = tree_data(obj, max_depth, min_count, anchor, groups, positive, max_children)
    db = obj.db if isinstance(obj, PatternSet) else obj
    ax = ax_or_new(ax, (7.0, 7.0))
    cols, cmap_items, cbar = _node_colors(G, color_by, db, top)
    total = max(G.nodes[ROOT]["count"], 1)

    def draw(v, a0, depth):
        ch = sorted(G.successors(v), key=lambda c: -G.nodes[c]["count"])
        a = a0
        for c in ch:
            span = 360.0 * G.nodes[c]["count"] / total
            r_in = hole + (depth) * ring_width
            ax.add_patch(Wedge((0, 0), r_in + ring_width, 90 - (a + span), 90 - a, width=ring_width * 0.97,
                               fc=cols[c], ec="white", lw=0.6))
            if span >= min_angle:
                mid = np.deg2rad(90 - (a + span / 2))
                rr = r_in + ring_width / 2
                rot = np.rad2deg(mid)
                rot = rot - 180 if 90 < (rot % 360) < 270 else rot
                ax.text(rr * np.cos(mid), rr * np.sin(mid), shorten(str(G.nodes[c]["item"]), 12),
                        ha="center", va="center", rotation=rot, fontsize=6.5, color=text_color(cols[c]))
            draw(c, a, depth + 1)
            a += span

    draw(ROOT, 0.0, 0)
    dmax = max(d["depth"] for _, d in G.nodes(data=True))
    R = hole + dmax * ring_width + 0.1
    ax.set_xlim(-R, R)
    ax.set_ylim(-R, R)
    ax.text(0, 0, center_text if center_text is not None else f"{total}\nsequences", ha="center", va="center",
            fontsize=9, color=INK)
    clean(ax)
    if cbar:
        _colorbar(ax, cbar)
    elif cmap_items:
        legend_patches({k: c for k, c in cmap_items.items() if c != OTHER}, ax, max_items=top)
    if title:
        ax.set_title(title, loc="left", fontsize=10, color=INK)
    return ax


def plot_icicle(
    obj,
    ax=None,
    max_depth: int | None = 5,
    min_count: int = 1,
    color_by: str = "item",
    time_aware: bool = False,
    anchor=None,
    groups=None,
    positive=None,
    top: int = 14,
    min_label: float = 0.035,
    max_children: int | None = None,
    title: str | None = None,
):
    """Icicle plot of the prefix tree (CoreFlow/LifeFlow style).

    Columns are depths (or, with ``time_aware=True``, the mean elapsed time from
    the start, as in LifeFlow), heights are numbers of sequences.
    """
    G = tree_data(obj, max_depth, min_count, anchor, groups, positive, max_children)
    db = obj.db if isinstance(obj, PatternSet) else obj
    ax = ax_or_new(ax, (8.5, 5.0))
    cols, cmap_items, cbar = _node_colors(G, color_by, db, top)
    total = max(G.nodes[ROOT]["count"], 1)
    rects = []

    def x_of(v):
        return G.nodes[v]["mean_time"] if time_aware else G.nodes[v]["depth"] - 1

    if time_aware:
        widths = {}
        for v in G:
            if v == ROOT:
                continue
            ch = list(G.successors(v))
            nxt = min((G.nodes[c]["mean_time"] for c in ch), default=None)
            widths[v] = (nxt - x_of(v)) if nxt is not None and nxt > x_of(v) else None
        known = [w for w in widths.values() if w]
        default_w = np.median(known) if known else 1.0
    else:
        widths, default_w = {}, 0.94

    def draw(v, y0):
        ch = sorted(G.successors(v), key=lambda c: -G.nodes[c]["count"])
        y = y0
        for c in ch:
            h = G.nodes[c]["count"] / total
            w = (widths.get(c) or default_w) * (0.94 if time_aware else 1.0)
            rects.append((x_of(c), y, w, h, c))
            draw(c, y)
            y += h

    draw(ROOT, 0.0)
    for x, y, w, h, c in rects:
        ax.add_patch(Rectangle((x, 1 - y - h), w, h, fc=cols[c], ec="white", lw=0.6))
        if h >= min_label:
            ax.text(x + 0.04 * (w if time_aware else 1), 1 - y - h / 2,
                    f"{shorten(str(G.nodes[c]['item']), 14)}  {G.nodes[c]['count']}", va="center", fontsize=6.5,
                    color=text_color(cols[c]), clip_on=True)
    if rects:
        xmax = max(x + w for x, _, w, _, _ in rects)
        ax.set_xlim(min(x for x, *_ in rects) - 0.02, xmax + 0.02)
    ax.set_ylim(0, 1)
    despine(ax, keep=("bottom",))
    ax.set_yticks([])
    if time_aware:
        ax.set_xlabel("mean elapsed time from the start" + (" (time units of the log)" if getattr(db, "has_times", False)
                                                              else " (steps)"), fontsize=8)
    else:
        ax.set_xticks(np.arange(max(d["depth"] for _, d in G.nodes(data=True))) + 0.47)
        ax.set_xticklabels([f"step {k + 1}" for k in range(len(ax.get_xticks()))], fontsize=8)
    if cbar:
        _colorbar(ax, cbar)
    elif cmap_items:
        legend_patches({k: c for k, c in cmap_items.items() if c != OTHER}, ax, max_items=top)
    if title:
        ax.set_title(title, loc="left", fontsize=10, color=INK)
    return ax


def plot_double_tree(
    db,
    anchor,
    ax=None,
    max_depth: int = 3,
    min_count: int = 2,
    top_children: int = 6,
    fontsize: tuple = (6.5, 15.0),
    title: str | None = None,
):
    """Word tree in both directions around a pivot event or pattern.

    The pivot sits in the middle; to the right the events that follow its first
    occurrence, to the left (mirrored) those that precede it. Font size and line
    width encode the number of sequences.
    """
    from ..networks import double_tree

    pat = db.pattern(anchor)
    before, after = double_tree(db, pat, max_depth, min_count)
    ax = ax_or_new(ax, (10.0, 6.0))
    n = max(after.nodes[ROOT]["count"], 1)

    def lay(T, sign):
        order = {}
        leaves = [0.0]

        def rec(v):
            ch = sorted(T.successors(v), key=lambda c: -T.nodes[c]["count"])[:top_children]
            if not ch:
                y = leaves[0]
                leaves[0] += 1
            else:
                ys = [rec(c) for c in ch]
                y = (ys[0] + ys[-1]) / 2
            order[v] = (sign * T.nodes[v]["depth"], y)
            return y

        rec(ROOT)
        ymax = max(leaves[0] - 1, 1)
        return {v: (x, 1 - y / ymax if ymax else 0.5) for v, (x, y) in order.items()}

    pa, pb = lay(after, 1), lay(before, -1)
    yc_a, yc_b = pa[ROOT][1], pb[ROOT][1]
    pb = {v: (x, y - yc_b + yc_a) for v, (x, y) in pb.items()}
    for T, P, sign in ((after, pa, 1), (before, pb, -1)):
        for a, b in T.edges():
            if a not in P or b not in P:
                continue
            (x0, y0), (x1, y1) = P[a], P[b]
            x0 += sign * (0.45 if a == ROOT else 0.32)
            x1 -= sign * 0.05
            c = T.nodes[b]["count"]
            verts = [(x0, y0), ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), (x1, y1)]
            ax.add_patch(PathPatch(Path(verts, [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4]),
                                   fc="none", ec=BRAND, lw=0.4 + 5 * c / n, alpha=0.35))
        for v, (x, y) in P.items():
            if v == ROOT:
                continue
            c = T.nodes[v]["count"]
            fs = fontsize[0] + (fontsize[1] - fontsize[0]) * np.sqrt(c / n)
            ax.text(x, y, f"{shorten(str(T.nodes[v]['item']), 14)}", ha="left" if sign > 0 else "right", va="center",
                    fontsize=fs, color=INK)
            ax.text(x, y - 0.035, f"{c}", ha="left" if sign > 0 else "right", va="top", fontsize=6, color=GRAY)
    from ..data import format_pattern

    ax.add_patch(FancyBboxPatch((-0.42, yc_a - 0.05), 0.84, 0.1, boxstyle="round,pad=0.02", fc=BRAND, ec="none"))
    ax.text(0, yc_a, shorten(format_pattern(pat, "arrow", db.labels), 20), ha="center", va="center", color="white",
            fontsize=fontsize[1] * 0.8, weight="bold")
    xs = [x for x, _ in list(pa.values()) + list(pb.values())]
    ax.set_xlim(min(xs) - 1.2, max(xs) + 1.6)
    ax.set_ylim(-0.12, 1.12)
    clean(ax, equal=False)
    ax.set_title(title or f"double tree around {format_pattern(pat, 'arrow', db.labels)} ({n} sequences)",
                 loc="left", fontsize=10, color=INK)
    return ax

