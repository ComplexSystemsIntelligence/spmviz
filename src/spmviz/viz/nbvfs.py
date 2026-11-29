"""Static drawing of the NBVFS maps (WN, CM, TM, fused)."""

from __future__ import annotations

import matplotlib.colors as mcolors
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Circle

from ._style import BRAND_SEQ, GRAY, INK, LIGHT, OTHER, ax_or_new, clean, item_colors, place_labels, scale, shorten

__all__ = ["plot_nbvfs", "plot_nbvfs_cm", "plot_nbvfs_tm", "plot_nbvfs_wn"]


def plot_nbvfs(
    model,
    ax=None,
    labels: str | int | list = "auto",
    label_style: str | None = None,
    start_items=None,
    context: bool = True,
    min_confidence: float | None = None,
    color_by: str | None = None,
    size_by: str | None = None,
    node_size: tuple = (18, 260),
    edge_width: tuple = (0.3, 3.2),
    legend: bool = True,
    rings: bool = True,
    title: str | None = None,
    fontsize: float = 7.5,
):
    """Draw a fitted :class:`~spmviz.NBVFS` map.

    Parameters
    ----------
    model : NBVFS
        A fitted model.
    labels : "auto", int, list or None
        ``"auto"`` labels everything up to 40 nodes, otherwise the 25 most
        supported; an int labels that many; a list labels the given patterns.
    label_style : {"added", "full"}, optional
        Label text: the added event (default of the WN map) or the whole sequence.
    start_items : item or list, optional
        Highlight the sequences starting with these events (the filter of the paper);
        with ``context=True`` the others stay as faint gray dots.
    min_confidence : float, optional
        Hide edges with lower confidence.
    color_by : {"length", "start", "confidence", "support"}, optional
        Default: length for WN, starting event for the MDS maps.
    size_by : {"support", "cum_confidence", "confidence"}, optional
        Default: cumulative confidence for WN, support for the MDS maps.
    node_size, edge_width : (min, max)
    legend, rings : bool
        Legend of the colors; guide circles of the WN circle layout.

    Returns
    -------
    matplotlib.axes.Axes
    """
    model._check()
    G, ps, method = model.graph_, model.patterns_, model.method
    wn = method == "wn"
    hier = wn and model.layout == "hierarchical"
    ax = ax_or_new(ax, (10.0, 5.6) if hier else ((7.2, 7.2) if wn else (7.6, 6.4)))
    color_by = color_by or ("length" if wn else "start")
    size_by = size_by or ("cum_confidence" if wn else "support")
    label_style = label_style or ("added" if wn else "full")
    nodes = [v for v, d in G.nodes(data=True) if "x" in d and np.isfinite(d["x"])]
    attrs = [G.nodes[v] for v in nodes]
    xy = np.array([[d["x"], d["y"]] for d in attrs])
    db = ps.db
    sel = np.ones(len(nodes), dtype=bool)
    if start_items is not None:
        want = start_items if isinstance(start_items, (list, tuple, set)) else [start_items]
        want = {db.label(i) if db is not None else str(i) for i in ps._as_items(list(want))}
        sel = np.array([d["start"] in want for d in attrs])
    # colors
    if color_by == "length":
        L = np.array([d["length"] for d in attrs])
        lmax = max(int(L.max()), 2)
        cmap = BRAND_SEQ
        cols = [cmap(0.25 + 0.75 * (lv - 1) / (lmax - 1)) for lv in L]
        cmapping = {f"length {k}": cmap(0.25 + 0.75 * (k - 1) / (lmax - 1)) for k in range(1, int(L.max()) + 1)}
    elif color_by == "start":
        starts = [d["start"] for d in attrs]
        order = [s for s, _ in sorted({s: sum(d["support"] for d in attrs if d["start"] == s and d["length"] == 1)
                                       for s in set(starts)}.items(), key=lambda kv: -kv[1])]
        cm = item_colors(order, top=14)
        cols = [cm[s] for s in starts]
        cmapping = {f"starts with {s}": cm[s] for s in order if cm[s] != OTHER}
    else:
        v = np.array([d[color_by] for d in attrs], dtype=float)
        cmap = BRAND_SEQ
        cols = [cmap(x) for x in scale(v, 0.2, 1.0)]
        cmapping = {}
    cols = np.array([np.asarray(mcolors.to_rgba(c)) for c in cols])
    sizes = scale([d[size_by] for d in attrs], *node_size)
    # rings of the circle layout
    if wn and model.layout == "circle" and rings:
        r = np.sqrt((xy**2).sum(1))
        for k in range(1, int(np.ceil(r.max())) + 1):
            ax.add_patch(Circle((0, 0), k, fill=False, lw=0.5, ls=(0, (2, 3)), color=LIGHT, zorder=0))
    # edges
    index = {v: k for k, v in enumerate(nodes)}
    segs, widths, ecols = [], [], []
    for a, b, d in G.edges(data=True):
        if a not in index or b not in index:
            continue
        if min_confidence is not None and d["confidence"] < min_confidence:
            continue
        ia, ib = index[a], index[b]
        segs.append([xy[ia], xy[ib]])
        widths.append(d["confidence"])
        on = sel[ia] and sel[ib]
        if wn:
            ecols.append((*cols[ib][:3], 0.55) if on else (*mcolors.to_rgb(LIGHT), 0.6))
        else:
            ecols.append((*cols[ib][:3], 0.6) if on else (*mcolors.to_rgb(LIGHT), 0.35))
    if segs:
        w = scale(widths, *edge_width, vmin=0.0, vmax=1.0)
        ax.add_collection(LineCollection(segs, linewidths=w, colors=ecols, zorder=1, capstyle="round"))
    # nodes
    if (~sel).any() and context:
        ax.scatter(xy[~sel, 0], xy[~sel, 1], s=np.minimum(sizes[~sel], 25), c=OTHER, lw=0, zorder=2, alpha=0.6)
    shown = sel if (context or start_items is None) else sel
    ax.scatter(xy[shown, 0], xy[shown, 1], s=sizes[shown], c=cols[shown], edgecolors="white", linewidths=0.6, zorder=3)
    # labels
    idx_shown = np.flatnonzero(shown)
    sup_shown = np.array([attrs[i]["support"] for i in idx_shown], dtype=float)
    if isinstance(labels, str) and labels == "auto":
        lab_idx, max_lab = idx_shown, (len(idx_shown) if len(idx_shown) <= 40 else 18)
    elif isinstance(labels, int):
        lab_idx, max_lab = idx_shown, labels
    elif labels is None:
        lab_idx, max_lab = idx_shown[:0], 0
    else:
        want = set(labels)
        lab_idx = np.array([i for i in idx_shown if nodes[i] in want], dtype=int)
        max_lab = len(lab_idx)
    span = np.ptp(xy, axis=0).max() if len(xy) > 1 else 1.0
    texts = []
    for i in range(len(nodes)):
        d = attrs[i]
        t = d["added"] if label_style == "added" else shorten(d["label"], 30)
        texts.append(d["label"] if (wn and d["length"] == 1) else t)
    if len(lab_idx) and max_lab:
        pri = np.full(len(nodes), -np.inf)
        pri[lab_idx] = [attrs[i]["support"] * (3.0 if attrs[i]["length"] == 1 else 1.0) for i in lab_idx]
        ax.set_xlim(xy[:, 0].min() - 0.06 * span, xy[:, 0].max() + 0.06 * span)
        ax.set_ylim(xy[:, 1].min() - 0.06 * span, xy[:, 1].max() + 0.06 * span)
        sel_xy = np.where(np.isfinite(pri)[:, None], xy, np.nan)
        place_labels(ax, sel_xy, texts, pri, max_labels=max_lab, min_dist=0.0 if hier else 0.02, fontsize=fontsize)
    del sup_shown
    pad = 0.06 * span
    ax.set_xlim(xy[:, 0].min() - pad, xy[:, 0].max() + pad)
    ax.set_ylim(xy[:, 1].min() - pad, xy[:, 1].max() + pad)
    clean(ax, equal=not hier)
    if legend:
        from matplotlib.patches import Patch

        hs = [Patch(facecolor=c, edgecolor="none", label=shorten(str(k), 28)) for k, c in list(cmapping.items())[:14]]
        hs += [Line2D([], [], color="none", label=" ")]
        hs += [Line2D([], [], color=GRAY, lw=float(scale([c], *edge_width, vmin=0, vmax=1)[0]), label=f"confidence {c:g}")
               for c in (0.25, 0.5, 1.0)]
        ax.legend(handles=hs, loc="upper left", bbox_to_anchor=(1.0, 1.0), frameon=False, fontsize=7.5)
    if title is None:
        names = {"wn": "NBVFS-WN weighted network", "cm": "NBVFS-CM confidence-based MDS",
                 "tm": "NBVFS-TM transaction-based MDS", "fused": "NBVFS fused-similarity MDS"}
        title = names[method]
    if title:
        ax.set_title(title, fontsize=10, color=INK, loc="left")
    return ax


def plot_nbvfs_wn(ps, layout: str = "circle", ax=None, start_items=None, weight: str = "confidence",
                  min_confidence: float = 0.0, **kw):
    """Fit and draw the weighted extension network (NBVFS-WN) of a pattern set."""
    from ..nbvfs import NBVFS

    m = NBVFS("wn", layout=layout, weight=weight, start_items=start_items, min_confidence=min_confidence).fit(ps)
    return plot_nbvfs(m, ax=ax, **kw)


def plot_nbvfs_cm(ps, ax=None, start_items=None, weight: str = "confidence", mds: str = "smacof", **kw):
    """Fit and draw the confidence-based MDS map (NBVFS-CM); ``start_items`` highlights trees."""
    from ..nbvfs import NBVFS

    m = NBVFS("cm", weight=weight, mds=mds).fit(ps)
    return plot_nbvfs(m, ax=ax, start_items=start_items, **kw)


def plot_nbvfs_tm(ps, ax=None, start_items=None, mds: str = "smacof", **kw):
    """Fit and draw the transaction-based MDS map (NBVFS-TM)."""
    from ..nbvfs import NBVFS

    m = NBVFS("tm", mds=mds).fit(ps)
    return plot_nbvfs(m, ax=ax, start_items=start_items, **kw)
