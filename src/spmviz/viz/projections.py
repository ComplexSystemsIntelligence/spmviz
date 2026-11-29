"""Placement views: measure scatter plots, embeddings, pattern communities and landscapes.

Patterns placed by two interestingness measures (Stolper, Perer & Gotz, 2014;
Gotz et al., 2014) or by a similarity projection (Jentner et al., 2018; the
NBVFS maps). Communities group patterns of the same sub-process; the landscape
is a weighted density of the map whose peaks name families of frequent patterns.
"""

from __future__ import annotations

import numpy as np
from matplotlib.collections import LineCollection
from scipy.spatial import ConvexHull

from ..embedding import fuse_similarities, landscape, mds
from ..networks import pattern_communities, similarity_matrix
from ._style import (
    BRAND_SEQ,
    INK,
    LIGHT,
    OTHER,
    ax_or_new,
    clean,
    despine,
    item_colors,
    legend_patches,
    place_labels,
    scale,
    shorten,
)

__all__ = ["embed_patterns", "plot_communities", "plot_embedding", "plot_landscape", "plot_pattern_scatter"]


def plot_pattern_scatter(ps, x: str = "rel_support", y: str = "confidence", ax=None, color_by: str = "length",
                         size_by: str = "support", connect: bool = True, labels: int = 12, logx: bool = False,
                         title: str | None = None):
    """Patterns as points in the plane of two measures, linked to their parents.

    Any column of :meth:`PatternSet.measures` can be an axis (``rel_support``,
    ``confidence``, ``cum_confidence``, ``lift``, ``leverage``, ``length``, ...).
    """
    df = ps.measures()
    X, Y = df[x].to_numpy(dtype=float), df[y].to_numpy(dtype=float)
    ax = ax_or_new(ax, (7.0, 5.2))
    if connect:
        par = ps.parents()
        segs = [[(X[j], Y[j]), (X[k], Y[k])] for k, j in enumerate(par) if j >= 0 and np.isfinite(Y[k]) and np.isfinite(Y[j])]
        ax.add_collection(LineCollection(segs, colors=LIGHT, linewidths=0.6, zorder=1))
    if color_by == "length":
        c = [BRAND_SEQ(0.25 + 0.75 * (v - 1) / max(df["length"].max() - 1, 1)) for v in df["length"]]
    elif color_by == "start":
        cm = item_colors(list(dict.fromkeys(df["start"])), top=14)
        c = [cm[s] for s in df["start"]]
    else:
        c = BRAND_SEQ(scale(df[color_by], 0.2, 1))
    s = scale(df[size_by], 15, 220)
    ax.scatter(X, Y, s=s, c=c, edgecolors="white", linewidths=0.5, zorder=2)
    if labels:
        xy = np.column_stack([X, Y])
        if logx:
            ax.set_xscale("log")
        place_labels(ax, xy, [shorten(t, 26) for t in df["pattern"]], df["support"].to_numpy(), max_labels=labels,
                     min_dist=0.0, fontsize=6.5)
    if logx:
        ax.set_xscale("log")
    ax.set_xlabel(x.replace("_", " "), fontsize=9)
    ax.set_ylabel(y.replace("_", " "), fontsize=9)
    ax.grid(True, color="0.93", lw=0.5)
    ax.set_axisbelow(True)
    despine(ax)
    ax.set_title(title or f"patterns by {x.replace('_', ' ')} and {y.replace('_', ' ')}", loc="left", fontsize=10, color=INK)
    return ax


def embed_patterns(ps, similarity="transaction", method: str = "smacof", **kw):
    """Coordinates of the patterns from a similarity (name, matrix, or a list of them to fuse).

    Returns ``(Y, S, stress)``.
    """
    if isinstance(similarity, (list, tuple)):
        mats = [similarity_matrix(ps, s) for s in similarity]
        S = fuse_similarities(mats, method=kw.pop("fusion", "snf"))
    else:
        S = similarity_matrix(ps, similarity, **{k: v for k, v in kw.items() if k in ("measure", "weight")})
    Y, stress = mds(1 - S, method)
    return Y, S, stress


def _colors_for(ps, color_by):
    if isinstance(color_by, (list, np.ndarray)):
        vals = list(color_by)
        cm = item_colors(list(dict.fromkeys(vals)), top=14)
        return [cm[v] for v in vals], {f"group {k}": c for k, c in cm.items() if c != OTHER}
    if color_by == "start":
        starts = [ps.db.label(i) if ps.db is not None else str(i) for i in ps.start_items()]
        tot: dict = {}
        for s_, sup in zip(starts, ps.support, strict=True):
            tot[s_] = tot.get(s_, 0) + sup
        cm = item_colors(sorted(tot, key=lambda k: -tot[k]), top=14)
        return [cm[s] for s in starts], {f"starts with {k}": c for k, c in cm.items() if c != OTHER}
    if color_by == "length":
        L = ps.lengths
        cm = {f"length {k}": BRAND_SEQ(0.25 + 0.75 * (k - 1) / max(L.max() - 1, 1)) for k in range(1, L.max() + 1)}
        return [cm[f"length {v}"] for v in L], cm
    raise ValueError("color_by must be 'start', 'length' or one label per pattern")


def plot_embedding(ps, similarity="transaction", method: str = "smacof", ax=None, color_by="start",
                   size_by: str = "support", labels: int = 15, edges: bool = True, title: str | None = None, **kw):
    """2-D map of the patterns from any similarity (or a fused list of similarities)."""
    Y, S, stress = embed_patterns(ps, similarity, method, **kw)
    cols, cmapping = _colors_for(ps, color_by)
    ax = ax_or_new(ax, (7.4, 6.2))
    if edges:
        par = ps.parents()
        segs = [[Y[j], Y[k]] for k, j in enumerate(par) if j >= 0]
        ax.add_collection(LineCollection(segs, colors=LIGHT, linewidths=0.7, zorder=1))
    sz = scale(ps.support if size_by == "support" else ps.measures()[size_by], 15, 240)
    ax.scatter(Y[:, 0], Y[:, 1], s=sz, c=cols, edgecolors="white", linewidths=0.5, zorder=2)
    clean(ax)
    ax.autoscale_view()
    place_labels(ax, Y, [shorten(t, 26) for t in ps.labels()], ps.support * ps.lengths, max_labels=labels, fontsize=6.5)
    legend_patches(cmapping, ax, max_items=14)
    name = similarity if isinstance(similarity, str) else ("fused" if isinstance(similarity, (list, tuple)) else "custom")
    st = "" if not np.isfinite(stress) else f" (stress {stress:.2f})"
    ax.set_title(title or f"{method.upper()} map of the {name} similarity{st}", loc="left", fontsize=10, color=INK)
    return ax


def plot_communities(ps, similarity="transaction", ax=None, knn: int = 8, resolution: float = 1.0, method: str = "smacof",
                     hulls: bool = True, labels_per_community: int = 2, seed: int = 0, title: str | None = None):
    """Pattern communities (Louvain) on the MDS map, with convex hulls and representative patterns.

    Each community is a candidate sub-process; :func:`spmviz.networks.sublogs`
    extracts its supporting sequences as a sub-log for process discovery.
    """
    lab, mod, _ = pattern_communities(ps, similarity, knn=knn, resolution=resolution, seed=seed)
    S = similarity_matrix(ps, similarity)
    Y, _ = mds(1 - S, method)
    k = lab.max() + 1
    cm = item_colors(list(range(k)), top=14)
    ax = ax_or_new(ax, (7.6, 6.4))
    names = ps.labels()
    for c in range(k):
        idx = np.flatnonzero(lab == c)
        col = cm[c]
        if hulls and len(idx) >= 3:
            try:
                h = ConvexHull(Y[idx])
                pts = Y[idx][h.vertices]
                ctr = pts.mean(0)
                pts = ctr + (pts - ctr) * 1.12
                ax.fill(pts[:, 0], pts[:, 1], color=col, alpha=0.12, lw=0)
                ax.plot(np.r_[pts[:, 0], pts[0, 0]], np.r_[pts[:, 1], pts[0, 1]], color=col, lw=0.8, alpha=0.6)
            except Exception:  # degenerate hull
                pass
        ax.scatter(Y[idx, 0], Y[idx, 1], s=scale(ps.support[idx], 15, 200, vmin=ps.support.min(), vmax=ps.support.max()),
                   c=col, edgecolors="white", linewidths=0.5, zorder=2, label=f"community {c + 1} ({len(idx)})")
    clean(ax)
    ax.autoscale_view()
    reps = []
    for c in range(k):
        idx = np.flatnonzero(lab == c)
        reps.extend(idx[np.argsort(-ps.lengths[idx] * ps.support[idx])[:labels_per_community]])
    pri = np.full(len(ps), -np.inf)
    pri[reps] = (ps.lengths * ps.support)[reps]
    place_labels(ax, np.where(np.isfinite(pri)[:, None], Y, np.nan), [shorten(t, 28) for t in names], pri,
                 max_labels=len(reps), min_dist=0.0, fontsize=6.5)
    ax.legend(loc="upper left", bbox_to_anchor=(1.04, 1.0), frameon=False, fontsize=7.5)
    ax.set_title(title or f"{k} pattern communities (modularity {mod:.2f})", loc="left", fontsize=10, color=INK)
    return ax


def plot_landscape(ps, similarity="transaction", method: str = "smacof", ax=None, levels: int = 12, peaks: int = 6,
                   bandwidth: float | None = None, points: bool = True, title: str | None = None):
    """Pattern landscape: support-weighted density of the MDS map as a terrain with labeled peaks."""
    Y, S, stress = embed_patterns(ps, similarity, method)
    gx, gy, Z = landscape(Y, ps.support, bandwidth=bandwidth)
    ax = ax_or_new(ax, (7.6, 6.2))
    ax.contourf(gx, gy, Z, levels=levels, cmap=BRAND_SEQ, alpha=0.9)
    ax.contour(gx, gy, Z, levels=levels, colors="white", linewidths=0.4, alpha=0.7)
    if points:
        ax.scatter(Y[:, 0], Y[:, 1], s=6, c=INK, alpha=0.5, lw=0)
    # local maxima of the grid
    from scipy.ndimage import maximum_filter

    mx = (Z == maximum_filter(Z, size=15)) & (Z > Z.max() * 0.08)
    pk = np.argwhere(mx)
    pk = pk[np.argsort(-Z[mx])][:peaks]
    names = ps.labels()
    for i, j in pk:
        p = np.array([gx[i, j], gy[i, j]])
        near = np.argsort(((Y - p) ** 2).sum(1))[:8]
        best = near[np.argmax(ps.support[near] * ps.lengths[near])]
        ax.annotate(shorten(names[best], 30), p, xytext=(0, 8), textcoords="offset points", ha="center", fontsize=7,
                    color="white", weight="bold",
                    bbox={"boxstyle": "round,pad=0.25", "fc": INK, "ec": "none", "alpha": 0.75})
    clean(ax, equal=True)
    ax.set_title(title or "pattern landscape (density of the map weighted by support)", loc="left", fontsize=10, color=INK)
    return ax

