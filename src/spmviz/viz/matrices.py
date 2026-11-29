"""Matrix views: transition matrices, pattern–sequence incidence, similarity heatmaps, grouped rule matrices.

Matrix representations scale to many patterns and avoid the clutter of
node-link drawings (Ghoniem, Fekete & Castagliola, 2004); seriation by
hierarchical clustering brings blocks of related patterns together. The grouped
matrix of rules follows arulesViz (Hahsler & Karpienko, 2017).
"""

from __future__ import annotations

import numpy as np
from matplotlib import pyplot as plt
from scipy.cluster.hierarchy import dendrogram, leaves_list, linkage
from scipy.spatial.distance import squareform

from ..networks import similarity_matrix, transition_graph
from ._style import BRAND, BRAND_HEAT, BRAND_SEQ, INK, ax_or_new, despine, item_colors, shorten

__all__ = ["plot_incidence", "plot_rules_matrix", "plot_similarity_matrix", "plot_transition_matrix", "seriate"]


def seriate(S: np.ndarray, method: str = "average") -> np.ndarray:
    """Order of rows/columns that places similar items next to each other (hierarchical clustering)."""
    if len(S) < 3:
        return np.arange(len(S))
    D = np.clip(1 - S, 0, None)
    D = (D + D.T) / 2
    np.fill_diagonal(D, 0)
    return leaves_list(linkage(squareform(D, checks=False), method=method, optimal_ordering=True))


def plot_transition_matrix(db, ax=None, normalize: str = "row", top: int = 15, start_end: bool = True,
                           annotate: bool = True, title: str | None = None):
    """Heatmap of first-order transition counts or probabilities (``normalize="row"``, ``None``)."""
    G = transition_graph(db, start_end=start_end)
    nodes = sorted(G, key=lambda v: -G.nodes[v]["count"])
    src = [v for v in nodes if v != "$"][:top]
    dst = [v for v in nodes if v != "▶"][:top]
    M = np.array([[G[a][b]["count"] if G.has_edge(a, b) else 0 for b in dst] for a in src], dtype=float)
    P = M / np.maximum(M.sum(1, keepdims=True), 1) if normalize == "row" else M
    ax = ax_or_new(ax, (0.42 * len(dst) + 2.5, 0.38 * len(src) + 1.8))
    im = ax.imshow(P, cmap=BRAND_HEAT, aspect="auto", vmin=0, vmax=1 if normalize == "row" else None)
    if annotate:
        thr = np.nanmax(P) * 0.55 if P.size else 0
        for i in range(len(src)):
            for j in range(len(dst)):
                if M[i, j]:
                    txt = f"{P[i, j]:.2f}" if normalize == "row" else f"{int(M[i, j])}"
                    ax.text(j, i, txt, ha="center", va="center", fontsize=6, color="white" if P[i, j] > thr else INK)
    ax.set_yticks(range(len(src)), [shorten(str(v), 16) for v in src], fontsize=7)
    ax.set_xticks(range(len(dst)), [shorten(str(v), 16) for v in dst], fontsize=7, rotation=60, ha="right")
    ax.set_ylabel("from", fontsize=8)
    ax.set_xlabel("to", fontsize=8)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = ax.figure.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cb.ax.tick_params(labelsize=7)
    cb.outline.set_visible(False)
    cb.set_label("P(next | current)" if normalize == "row" else "transitions", fontsize=8)
    ax.set_title(title or "transition matrix", loc="left", fontsize=10, color=INK)
    return ax


def plot_incidence(ps, ax=None, top: int | None = 60, max_sequences: int | None = 400, order: str = "seriate",
                   color_by: str = "start", title: str | None = None):
    """Pattern–sequence incidence matrix :math:`\\mathbf{T}` with seriated rows and columns.

    Rows are patterns, columns supporting sequences; blocks are groups of
    patterns that occur together (the matrix behind the NBVFS-TM map). Cells are
    colored by the first event of the pattern.
    """
    sub = ps.top(top) if top else ps
    T = sub.incidence(sparse=False).astype(float)
    used = np.flatnonzero(T.sum(0) > 0)
    if max_sequences and len(used) > max_sequences:
        used = used[np.argsort(-T[:, used].sum(0), kind="stable")[:max_sequences]]
    T = T[:, used]
    if order == "seriate" and T.shape[0] > 2:
        from ..measures import transaction_similarity

        r = seriate(transaction_similarity(sub))
        inter = T.T @ T
        size = np.diag(inter)
        Sc = inter / np.maximum(size[:, None] + size[None, :] - inter, 1)
        np.fill_diagonal(Sc, 1)
        c = seriate(Sc)
    else:
        r, c = np.arange(T.shape[0]), np.arange(T.shape[1])
    T = T[r][:, c]
    starts = [sub.db.label(sub.start_items()[k]) if sub.db is not None else str(sub.start_items()[k]) for k in r]
    cm = item_colors(list(dict.fromkeys(starts)))
    import matplotlib.colors as mcolors

    rgb = np.ones((*T.shape, 3))
    for i, s in enumerate(starts):
        rgb[i, T[i] > 0] = mcolors.to_rgb(cm[s] if color_by == "start" else BRAND)
    ax = ax_or_new(ax, (9.0, max(3.0, 0.16 * T.shape[0] + 1.2)))
    ax.imshow(rgb, aspect="auto", interpolation="nearest")
    labels = sub.labels()
    ax.set_yticks(range(T.shape[0]), [shorten(labels[k], 34) for k in r], fontsize=max(4.5, min(7.5, 300 / T.shape[0])))
    ax.set_xticks([])
    ax.set_xlabel(f"{T.shape[1]} supporting sequences (seriated)", fontsize=8)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title(title or "pattern–sequence incidence matrix", loc="left", fontsize=10, color=INK)
    return ax


def plot_similarity_matrix(ps, similarity="transaction", ax=None, top: int | None = 50, dendro: bool = True,
                           labels: bool = True, title: str | None = None, **kw):
    """Seriated heatmap of a pattern similarity with its dendrogram."""
    sub = ps.top(top) if top else ps
    S = similarity_matrix(sub, similarity, **kw)
    n = len(S)
    if ax is None:
        fig = plt.figure(figsize=(8.0, 7.0))
        if dendro and n > 2:
            axd = fig.add_axes([0.08, 0.80, 0.62, 0.15])
            ax = fig.add_axes([0.08, 0.08, 0.62, 0.70])
        else:
            axd, ax = None, fig.add_axes([0.08, 0.08, 0.62, 0.85])
    else:
        axd = None
    if n > 2:
        D = np.clip(1 - S, 0, None)
        D = (D + D.T) / 2
        np.fill_diagonal(D, 0)
        Z = linkage(squareform(D, checks=False), "average", optimal_ordering=True)
        order = leaves_list(Z)
        if axd is not None:
            dendrogram(Z, ax=axd, color_threshold=0, above_threshold_color=BRAND, no_labels=True)
            axd.set_axis_off()
    else:
        order = np.arange(n)
    im = ax.imshow(S[np.ix_(order, order)], cmap=BRAND_HEAT, vmin=0, vmax=1, interpolation="nearest")
    lab = sub.labels()
    if labels:
        ax.set_yticks(range(n), [shorten(lab[k], 30) for k in order], fontsize=max(4.5, min(7, 260 / n)))
        ax.yaxis.tick_right()
    else:
        ax.set_yticks([])
    ax.set_xticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    cb = ax.figure.colorbar(im, ax=ax, fraction=0.035, pad=0.30 if labels else 0.02, location="left")
    cb.ax.tick_params(labelsize=7)
    cb.outline.set_visible(False)
    name = similarity if isinstance(similarity, str) else "custom"
    ax.set_title(title or f"{name} similarity of {n} patterns", loc="left", fontsize=10, color=INK)
    return ax


def plot_rules_matrix(ps_or_rules, ax=None, min_confidence: float = 0.0, top_antecedents: int = 15,
                      top_consequents: int = 12, color: str = "lift", title: str | None = None):
    """Grouped matrix of sequential rules: antecedents in columns, consequents in rows.

    Balloon area is the support and color the lift (or the confidence) of the
    rule; antecedents and consequents are sorted by their total support.
    """
    import pandas as pd

    rules = ps_or_rules if isinstance(ps_or_rules, pd.DataFrame) else ps_or_rules.rules(min_confidence)
    rules = rules[rules["confidence"] >= min_confidence]
    if rules.empty:
        raise ValueError("no rules to draw")
    A = rules.groupby("antecedent")["support"].sum().sort_values(ascending=False).index[:top_antecedents]
    C = rules.groupby("consequent")["support"].sum().sort_values(ascending=False).index[:top_consequents]
    sub = rules[rules["antecedent"].isin(A) & rules["consequent"].isin(C)]
    xa = {a: k for k, a in enumerate(A)}
    yc = {c: k for k, c in enumerate(C)}
    ax = ax_or_new(ax, (0.55 * len(A) + 3.0, 0.42 * len(C) + 2.6))
    vals = sub[color].to_numpy(dtype=float)
    sc = ax.scatter([xa[a] for a in sub["antecedent"]], [yc[c] for c in sub["consequent"]],
                    s=40 + 900 * sub["support"] / rules["support"].max(), c=vals, cmap=BRAND_SEQ,
                    edgecolors="white", linewidths=0.5)
    ax.set_xticks(range(len(A)), [shorten(a, 22) for a in A], rotation=60, ha="right", fontsize=7)
    ax.set_yticks(range(len(C)), [shorten(c, 22) for c in C], fontsize=7)
    ax.set_xlim(-0.6, len(A) - 0.4)
    ax.set_ylim(len(C) - 0.4, -0.6)
    ax.set_xlabel("antecedent (left-hand side)", fontsize=8)
    ax.set_ylabel("consequent ⇒", fontsize=8)
    ax.grid(True, color="0.92", lw=0.5)
    ax.set_axisbelow(True)
    despine(ax, keep=())
    cb = ax.figure.colorbar(sc, ax=ax, fraction=0.04, pad=0.02)
    cb.set_label(color, fontsize=8)
    cb.ax.tick_params(labelsize=7)
    cb.outline.set_visible(False)
    ax.set_title(title or "grouped matrix of sequential rules (size: support)", loc="left", fontsize=10, color=INK)
    return ax

