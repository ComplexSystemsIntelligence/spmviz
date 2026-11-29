"""Flow views: Sankey diagrams, transition graphs, chord diagrams, MatrixWave, higher-order networks.

Sankey and alluvial diagrams show how sequences move between events step by
step (Frequence: Perer & Wang, 2014; Riehmann, Hanfler & Froehlich, 2005); the
transition graph is the directly-follows graph of process mining (van der Aalst,
2016) and the state-transition view of Session Viewer (Lam et al., 2007);
MatrixWave replaces the ribbons by transition matrices (Zhao et al., 2015).
"""

from __future__ import annotations

from collections import Counter, defaultdict

import networkx as nx
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.patches import FancyArrowPatch, PathPatch, Rectangle, Wedge
from matplotlib.path import Path

from ..measures import END
from ..networks import START, higher_order_network, transition_graph
from ._style import (
    BRAND_HEAT,
    BRAND_SEQ,
    GRAY,
    INK,
    OTHER,
    ax_or_new,
    clean,
    db_colors,
    item_colors,
    scale,
    shorten,
    text_color,
)

__all__ = [
    "plot_chord",
    "plot_growth_sankey",
    "plot_hon",
    "plot_matrixwave",
    "plot_sankey",
    "plot_transition_graph",
]


def _ribbon(ax, x0, y0a, y0b, x1, y1a, y1b, color, alpha=0.45):
    xm = (x0 + x1) / 2
    verts = [(x0, y0a), (xm, y0a), (xm, y1a), (x1, y1a), (x1, y1b), (xm, y1b), (xm, y0b), (x0, y0b), (x0, y0a)]
    codes = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4,
             Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), fc=color, ec="none", alpha=alpha, zorder=1))


def _sankey(ax, columns, flows, colors, gap=0.02, node_w=0.12, label_min=0.02, total=None, display=None):
    """columns: list of {node: count}; flows: list of {(a, b): count} between consecutive columns."""
    total = total or max(sum(c.values()) for c in columns)
    ypos = []
    for col in columns:
        order = sorted(col, key=lambda k: (k == END, -col[k]))
        y, d = 1.0, {}
        for k in order:
            h = col[k] / total * (1 - gap * max(len(col) - 1, 0))
            d[k] = (y - h, y)
            y -= h + gap
        ypos.append(d)
    for t, F in enumerate(flows):
        out_off = {k: v[1] for k, v in ypos[t].items()}
        in_off = {k: v[1] for k, v in ypos[t + 1].items()}
        for (a, b), c in sorted(F.items(), key=lambda kv: (list(ypos[t]).index(kv[0][0]), list(ypos[t + 1]).index(kv[0][1]))):
            h = c / total * (1 - gap * max(len(columns[t]) - 1, 0))
            h2 = c / total * (1 - gap * max(len(columns[t + 1]) - 1, 0))
            y0, y1 = out_off[a], in_off[b]
            _ribbon(ax, t + node_w / 2, y0, y0 - h, t + 1 - node_w / 2, y1, y1 - h2, colors.get(a, OTHER))
            out_off[a] -= h
            in_off[b] -= h2
    for t, d in enumerate(ypos):
        for k, (lo, hi) in d.items():
            col = colors.get(k, OTHER) if k != END else "#FFFFFF"
            ax.add_patch(Rectangle((t - node_w / 2, lo), node_w, hi - lo, fc=col, ec=GRAY if k == END else "none", lw=0.5, zorder=2))
            if hi - lo >= label_min:
                name = display.get(k, k) if display else k
                ax.text(t + node_w / 2 + 0.03, (lo + hi) / 2, f"{shorten(str(name), 16)} ({columns[t][k]})",
                        va="center", fontsize=6.5, color=INK, zorder=3)
    ax.set_xlim(-0.3, len(columns) - 0.3 + 0.4)
    ax.set_ylim(-0.02, 1.02)


def plot_sankey(db, ax=None, max_steps: int = 5, top: int = 8, min_count: int = 1, anchor=None,
                show_end: bool = True, title: str | None = None):
    """Alluvial diagram of the first steps of the sequences.

    Column ``t`` stacks the events found at position ``t``; ribbons carry the
    sequences to the next position. Events outside the ``top`` most frequent of
    a column are merged into ``"other"``; ``"$"`` marks sequences that ended.
    With ``anchor`` the sequences are aligned at the end of the first occurrence
    of a pattern (the steps that *follow* it).
    """
    from ..data import find_occurrence

    pat = db.pattern(anchor) if anchor is not None else None
    rows = []
    for s in db:
        if pat is not None:
            occ = find_occurrence(s, pat)
            if occ is None:
                continue
            s = s[occ[-1] + 1:]
        toks = [db.label(e[0]) if len(e) == 1 else "(" + ",".join(db.label(i) for i in e) + ")" for e in s[:max_steps]]
        if show_end and len(toks) < max_steps:
            toks = toks + [END]
        rows.append(toks)
    counts = [Counter(r[t] for r in rows if len(r) > t) for t in range(max_steps)]
    keep = [set(k for k, _ in c.most_common(top)) | {END} for c in counts]

    def norm(t, k):
        return k if k in keep[t] else "other"

    columns, flows = [], []
    for t in range(max_steps):
        col = Counter(norm(t, r[t]) for r in rows if len(r) > t)
        col = Counter({k: v for k, v in col.items() if v >= min_count})
        if not col:
            break
        columns.append(col)
    for t in range(len(columns) - 1):
        F = Counter((norm(t, r[t]), norm(t + 1, r[t + 1])) for r in rows if len(r) > t + 1)
        F = Counter({k: v for k, v in F.items() if k[0] in columns[t] and k[1] in columns[t + 1]})
        flows.append(F)
    colors = db_colors(db, top=20)
    colors["other"] = OTHER
    ax = ax_or_new(ax, (9.0, 5.5))
    _sankey(ax, columns, flows, colors)
    clean(ax, equal=False)
    for t in range(len(columns)):
        ax.text(t, 1.04, f"step {t + 1}", ha="center", fontsize=8, color=GRAY)
    ax.set_title(title or f"Sankey diagram of {len(rows)} sequences", loc="left", fontsize=10, color=INK, pad=14)
    return ax


def plot_growth_sankey(ps, ax=None, start_items=None, max_length: int = 4, top: int = 6, title: str | None = None):
    """How support splits when frequent sequences grow (support flows of the extension network).

    Column ``k`` holds the patterns of length ``k`` (the ``top`` most supported
    children of each kept pattern); a ribbon carries the support of a child from
    its parent. The rest of a parent's support (sequences in which it is not
    extended by a kept child) flows to *stop*.
    """
    sub = ps.filter(max_length=max_length, starts_with=start_items) if start_items is not None else ps.filter(max_length=max_length)
    par = sub.parents()
    sup = sub.support
    labels = sub.labels()
    lab_short = [sub.db.label(i) if sub.db is not None else str(i) for i in sub.last_items()]
    roots = [k for k in np.flatnonzero(par < 0)]
    roots = sorted(roots, key=lambda k: -sup[k])[:top]
    columns = [Counter({labels[k]: int(sup[k]) for k in roots})]
    flows = []
    frontier = roots
    children = sub.children()
    for _ in range(1, max_length):
        nxt, F = [], Counter()
        col = Counter()
        for k in frontier:
            ch = sorted(children[k], key=lambda c: -sup[c])[:top]
            used = 0
            for c in ch:
                F[(labels[k], labels[c])] += int(sup[c])
                col[labels[c]] += int(sup[c])
                used += int(sup[c])
                nxt.append(c)
            rest = int(sup[k]) - used
            if rest > 0:
                F[(labels[k], "stop")] += rest
                col["stop"] += rest
        if not nxt:
            break
        columns.append(col)
        flows.append(F)
        frontier = nxt
    starts = {labels[k]: (sub.db.label(sub.start_items()[k]) if sub.db is not None else str(sub.start_items()[k])) for k in range(len(sub))}
    order = [starts[labels[k]] for k in roots]
    cm = item_colors(order)
    colors = {lab: cm.get(starts.get(lab), OTHER) for lab in labels}
    colors["stop"] = "#FFFFFF"
    ax = ax_or_new(ax, (10.0, 6.0))
    # print the added event only, the column tells the length
    short = {labels[k]: lab_short[k] for k in range(len(sub))}
    short["stop"] = "stop"
    _sankey(ax, columns, flows, colors, label_min=0.025, display=short)
    clean(ax, equal=False)
    for t in range(len(columns)):
        ax.text(t, 1.04, f"length {t + 1}", ha="center", fontsize=8, color=GRAY)
    ax.set_title(title or "support flow of growing sequences", loc="left", fontsize=10, color=INK, pad=14)
    return ax


def _arrow(ax, p0, p1, lw, color, rad=0.15, alpha=0.8, z=1, shrink=10):
    ax.add_patch(FancyArrowPatch(p0, p1, connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>",
                                 mutation_scale=6 + 2 * lw, lw=lw, color=color, alpha=alpha, zorder=z,
                                 shrinkA=shrink, shrinkB=shrink))


def plot_transition_graph(db, ax=None, min_count: int = 1, min_probability: float = 0.0, top_edges: int | None = 60,
                          layout: str = "layered", start_end: bool = True, labels: str = "count",
                          title: str | None = None, seed: int = 0):
    """Directly-follows graph: node size = occurrences, edge width = transitions, color = probability.

    Parameters
    ----------
    min_count, min_probability : filters of the edges
    top_edges : int, optional
        Keep the strongest edges only (the frequency slider of process-mining tools).
    layout : {"layered", "spring", "circular", "kamada_kawai"}
    labels : {"count", "probability", None}
        Edge labels.
    """
    from ..layout import layered_layout

    G = transition_graph(db, min_count, start_end)
    E = [(a, b, d) for a, b, d in G.edges(data=True) if d["probability"] >= min_probability]
    E.sort(key=lambda e: -e[2]["count"])
    if top_edges:
        E = E[:top_edges]
    H = nx.DiGraph()
    H.add_nodes_from((v, G.nodes[v]) for v in G)
    H.add_edges_from((a, b, d) for a, b, d in E)
    H.remove_nodes_from([v for v in list(H) if H.degree(v) == 0])
    if layout == "layered":
        pos = layered_layout(H)
    elif layout == "spring":
        pos = nx.spring_layout(H, weight="weight", seed=seed)
    elif layout == "circular":
        pos = nx.circular_layout(H)
    else:
        pos = nx.kamada_kawai_layout(H)
    xy0 = np.array(list(pos.values()))
    ax = ax_or_new(ax, (9.0, float(np.clip(1.2 * np.ptp(xy0[:, 1]) + 2.0, 3.5, 9.0))) if layout == "layered" else (9.0, 6.0))
    cols = db_colors(db, top=20)
    counts = np.array([H.nodes[v]["count"] for v in H])
    sizes = dict(zip(H, scale(np.sqrt(counts), 220, 1100), strict=True))
    emax = max((d["count"] for _, _, d in H.edges(data=True)), default=1)
    for a, b, d in H.edges(data=True):
        lw = 0.6 + 5.0 * d["count"] / emax
        col = BRAND_SEQ(0.3 + 0.7 * d["probability"])
        if a == b:
            x, y = pos[a]
            ax.add_patch(FancyArrowPatch((x - 0.02, y + 0.03), (x + 0.02, y + 0.03), connectionstyle="arc3,rad=-2.2",
                                         arrowstyle="-|>", mutation_scale=7, lw=lw, color=col, alpha=0.8))
            continue
        rad = 0.18 if H.has_edge(b, a) else 0.08
        _arrow(ax, pos[a], pos[b], lw, col, rad=rad, shrink=np.sqrt(sizes[b]) / 2.2)
        if labels:
            xm = (pos[a][0] + pos[b][0]) / 2
            ym = (pos[a][1] + pos[b][1]) / 2
            txt = str(d["count"]) if labels == "count" else f"{d['probability']:.2f}"
            ax.text(xm, ym, txt, fontsize=6, color=GRAY, ha="center", va="center",
                    bbox={"fc": "white", "ec": "none", "pad": 0.3, "alpha": 0.8})
    for v in H:
        c = "#FFFFFF" if v in (START, END) else cols.get(v, OTHER)
        ax.scatter(*pos[v], s=sizes[v], c=c, edgecolors=INK if v in (START, END) else "white", linewidths=0.8, zorder=3)
        ax.text(*pos[v], shorten(str(v), 14), ha="center", va="center", fontsize=7,
                color=text_color(c) if v not in (START, END) else INK, zorder=4)
    xy = np.array(list(pos.values()))
    pad = 0.12 * max(np.ptp(xy, axis=0).max(), 1e-9)
    ax.set_xlim(xy[:, 0].min() - pad, xy[:, 0].max() + pad)
    ax.set_ylim(xy[:, 1].min() - pad, xy[:, 1].max() + pad)
    clean(ax, equal=False)
    ax.set_title(title or "transition (directly-follows) graph", loc="left", fontsize=10, color=INK)
    return ax


def plot_chord(db, ax=None, top: int = 10, min_count: int = 1, self_loops: bool = False, title: str | None = None):
    """Chord diagram of the transitions between the ``top`` most frequent events."""
    G = transition_graph(db, min_count, start_end=False, self_loops=self_loops)
    nodes = sorted([v for v in G], key=lambda v: -G.nodes[v]["count"])[:top]
    M = np.zeros((len(nodes), len(nodes)))
    ix = {v: k for k, v in enumerate(nodes)}
    for a, b, d in G.edges(data=True):
        if a in ix and b in ix and (self_loops or a != b):
            M[ix[a], ix[b]] = d["count"]
    tot = M.sum(1) + M.sum(0)
    if tot.sum() == 0:
        raise ValueError("no transitions among the selected events")
    gap = 2.0
    ang = (360 - gap * len(nodes)) * tot / tot.sum()
    starts = np.concatenate([[0], np.cumsum(ang + gap)])[:-1]
    cols = db_colors(db, top=20)
    ax = ax_or_new(ax, (7.0, 7.0))
    for k, v in enumerate(nodes):
        ax.add_patch(Wedge((0, 0), 1.08, 90 - starts[k] - ang[k], 90 - starts[k], width=0.07, fc=cols.get(v, OTHER), ec="none"))
        mid = np.deg2rad(90 - starts[k] - ang[k] / 2)
        rot = np.rad2deg(mid)
        ha = "left" if np.cos(mid) >= 0 else "right"
        rot = rot if np.cos(mid) >= 0 else rot + 180
        ax.text(1.13 * np.cos(mid), 1.13 * np.sin(mid), shorten(str(v), 16), rotation=rot, rotation_mode="anchor",
                ha=ha, va="center", fontsize=7, color=INK)
    off_out = starts.copy()
    off_in = starts + ang * (M.sum(1) / np.maximum(tot, 1))

    def pt(a):
        r = np.deg2rad(90 - a)
        return (np.cos(r), np.sin(r))

    for i in range(len(nodes)):
        for j in range(len(nodes)):
            c = M[i, j]
            if c <= 0:
                continue
            wi = ang[i] * c / tot[i]
            wj = ang[j] * c / tot[j]
            a0, a1 = off_out[i], off_out[i] + wi
            b0, b1 = off_in[j], off_in[j] + wj
            off_out[i] += wi
            off_in[j] += wj
            p_a0, p_a1, p_b0, p_b1 = pt(a0), pt(a1), pt(b0), pt(b1)
            verts = [p_a0, (0, 0), p_b1, p_b0, (0, 0), p_a1, p_a0]
            codes = [Path.MOVETO, Path.CURVE3, Path.CURVE3, Path.LINETO, Path.CURVE3, Path.CURVE3, Path.CLOSEPOLY]
            ax.add_patch(PathPatch(Path(verts, codes), fc=cols.get(nodes[i], OTHER), ec="none", alpha=0.45))
    ax.set_xlim(-1.45, 1.45)
    ax.set_ylim(-1.45, 1.45)
    clean(ax)
    ax.set_title(title or "chord diagram of transitions (colored by source)", loc="left", fontsize=10, color=INK)
    return ax


def plot_matrixwave(db, steps: int = 4, top: int = 8, figsize=None, title: str | None = None):
    """MatrixWave-style sequence of transition matrices between consecutive steps.

    Matrix ``t`` has the events of step ``t`` in rows and those of step ``t+1``
    in columns; cell color is the share of the sequences of the row event.
    Returns the figure.
    """
    rows = [[db.label(e[0]) if len(e) == 1 else "(" + ",".join(db.label(i) for i in e) + ")" for e in s[: steps + 1]] + [END]
            for s in db]
    fig, axes = plt.subplots(1, steps, figsize=figsize or (3.0 * steps, 3.4), constrained_layout=True)
    axes = np.atleast_1d(axes)
    for t, ax in enumerate(axes):
        pairs = Counter((r[t], r[t + 1]) for r in rows if len(r) > t + 1 and r[t] != END)
        ra = [k for k, _ in Counter(a for a, _ in pairs.elements()).most_common(top)]
        cb = [k for k, _ in Counter(b for _, b in pairs.elements()).most_common(top)]
        M = np.array([[pairs.get((a, b), 0) for b in cb] for a in ra], dtype=float)
        P = M / np.maximum(M.sum(1, keepdims=True), 1)
        ax.imshow(P, cmap=BRAND_HEAT, vmin=0, vmax=1, aspect="auto")
        for i in range(len(ra)):
            for j in range(len(cb)):
                if M[i, j]:
                    ax.text(j, i, int(M[i, j]), ha="center", va="center", fontsize=6,
                            color="white" if P[i, j] > 0.55 else INK)
        ax.set_yticks(range(len(ra)), [shorten(a, 12) for a in ra], fontsize=7)
        ax.set_xticks(range(len(cb)), [shorten(b, 12) for b in cb], fontsize=7, rotation=60, ha="right")
        ax.set_title(f"step {t + 1} → {t + 2}", fontsize=8, color=INK)
        for s in ax.spines.values():
            s.set_visible(False)
    fig.suptitle(title or "transition matrices between consecutive steps", x=0.01, ha="left", fontsize=10, color=INK)
    return fig


def plot_hon(obj, ax=None, max_order: int = 3, min_support: int = 5, threshold=None, top_nodes: int | None = 40,
             min_probability: float = 0.05, title: str | None = None, seed: int = 0):
    """Pattern-induced higher-order network (memory nodes around their first-order event).

    ``obj`` is a database (the network is built with
    :func:`spmviz.networks.higher_order_network`) or a prebuilt network. First-
    order nodes lie on a circle; a memory node ``c|a.b`` sits outside its event
    ``c`` with a ring whose thickness grows with its order, so the frequent
    sequences that change the next step stand out.
    """
    G = obj if isinstance(obj, nx.DiGraph) else higher_order_network(obj, max_order, min_support, threshold)
    first = [v for v, d in G.nodes(data=True) if d["order"] == 1 and v != END]
    first = sorted(first, key=lambda v: -G.nodes[v]["count"])
    keep_first = first[:top_nodes] if top_nodes else first
    nodes = [v for v, d in G.nodes(data=True) if d["item"] in keep_first or (v == END)]
    ang = {v: 2 * np.pi * k / max(len(keep_first), 1) for k, v in enumerate(keep_first)}
    pos = {}
    memo = defaultdict(list)
    for v in nodes:
        d = G.nodes[v]
        if v == END:
            continue
        if d["order"] == 1:
            pos[v] = np.array([np.cos(ang[v]), np.sin(ang[v])])
        else:
            memo[d["item"]].append(v)
    for it, vs in memo.items():
        vs = sorted(vs, key=lambda v: (G.nodes[v]["order"], v))
        for k, v in enumerate(vs):
            a = ang[it] + (k - (len(vs) - 1) / 2) * 0.12
            r = 1.0 + 0.28 * G.nodes[v]["order"] - 0.1
            pos[v] = np.array([r * np.cos(a), r * np.sin(a)])
    if END in nodes:
        pos[END] = np.array([0.0, 0.0])
    cols = item_colors(keep_first, top=20)
    ax = ax_or_new(ax, (8.0, 8.0))
    for a, b, d in G.edges(data=True):
        if a in pos and b in pos and d["probability"] >= min_probability and a != b:
            c = cols.get(G.nodes[a]["item"], OTHER)
            _arrow(ax, pos[a], pos[b], 0.3 + 2.5 * d["probability"], c, rad=0.2, alpha=0.35, shrink=6)
    for v, p in pos.items():
        d = G.nodes[v]
        c = cols.get(d["item"], "#FFFFFF")
        size = 30 + 260 * np.sqrt(d["count"] / max(G.nodes[keep_first[0]]["count"], 1)) if keep_first else 60
        ax.scatter(*p, s=size, c=c if v != END else "#FFFFFF", edgecolors=INK if d["order"] > 1 or v == END else "white",
                   linewidths=0.6 + 0.8 * (d["order"] - 1), zorder=3)
        txt = v if d["order"] > 1 else str(v)
        ax.text(p[0] * 1.06, p[1] * 1.06, shorten(txt, 18), fontsize=6.5 if d["order"] > 1 else 7.5,
                color=INK, ha="left" if p[0] >= 0 else "right", va="center", zorder=4)
    lim = max(np.abs(np.array(list(pos.values()))).max() * 1.35, 1.5)
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    clean(ax)
    n_mem = sum(1 for _, d in G.nodes(data=True) if d["order"] > 1)
    ax.set_title(title or f"higher-order network: {len(keep_first)} events, {n_mem} memory nodes", loc="left",
                 fontsize=10, color=INK)
    return ax

