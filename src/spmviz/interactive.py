"""Interactive figures (plotly) and network pages (pyvis).

Both libraries are optional (``pip install "spmviz[interactive]"``). Plotly
figures render in notebooks and in the documentation; ``fig.write_html`` saves
a standalone page. ``to_pyvis`` reproduces the physics-based, draggable view of
the original NbVFS implementation.
"""

from __future__ import annotations

import networkx as nx
import numpy as np

from .networks import ROOT
from .viz._style import BRAND_SEQ, OTHER, db_colors, item_colors

__all__ = [
    "embedding_figure",
    "icicle_figure",
    "nbvfs_figure",
    "network_figure",
    "sankey_figure",
    "sunburst_figure",
    "to_pyvis",
    "treemap_figure",
]


def _go():
    import plotly.graph_objects as go

    return go


def _hierarchy(db, max_depth, min_count, anchor=None):
    from .patterns import PatternSet
    from .viz.trees import tree_data

    if isinstance(db, PatternSet):
        db = db.db
    G = tree_data(db, max_depth, min_count, anchor)
    cols = db_colors(db, top=20)
    ids, labels, parents, values, colors, hover = [], [], [], [], [], []
    for v, d in G.nodes(data=True):
        if v == ROOT:
            continue
        p = next(iter(G.predecessors(v)))
        ids.append(v)
        labels.append(str(d["item"]))
        parents.append("" if p == ROOT else p)
        values.append(int(d["count"]))
        colors.append(cols.get(d["item"], OTHER))
        hover.append(f"{d['path']}<br>{d['count']} sequences<br>{d['n_end']} end here<br>next-event entropy {d['entropy']:.2f} bits")
    return ids, labels, parents, values, colors, hover


def sunburst_figure(db, max_depth: int = 4, min_count: int = 1, anchor=None, title: str | None = None):
    """Zoomable sunburst of the sequence prefixes (click a wedge to zoom in)."""
    go = _go()
    ids, labels, parents, values, colors, hover = _hierarchy(db, max_depth, min_count, anchor)
    fig = go.Figure(go.Sunburst(ids=ids, labels=labels, parents=parents, values=values, branchvalues="total",
                                marker={"colors": colors}, hovertext=hover, hoverinfo="text", insidetextorientation="radial"))
    fig.update_layout(margin={"t": 40, "l": 0, "r": 0, "b": 0}, title=title or "sequences sunburst")
    return fig


def icicle_figure(db, max_depth: int = 5, min_count: int = 1, anchor=None, title: str | None = None):
    """Zoomable icicle of the sequence prefixes."""
    go = _go()
    ids, labels, parents, values, colors, hover = _hierarchy(db, max_depth, min_count, anchor)
    fig = go.Figure(go.Icicle(ids=ids, labels=labels, parents=parents, values=values, branchvalues="total",
                              marker={"colors": colors}, hovertext=hover, hoverinfo="text", tiling={"orientation": "h"}))
    fig.update_layout(margin={"t": 40, "l": 0, "r": 0, "b": 0}, title=title or "icicle of the sequences")
    return fig


def treemap_figure(db, max_depth: int = 3, min_count: int = 1, anchor=None, title: str | None = None):
    """Treemap of the sequence prefixes."""
    go = _go()
    ids, labels, parents, values, colors, hover = _hierarchy(db, max_depth, min_count, anchor)
    fig = go.Figure(go.Treemap(ids=ids, labels=labels, parents=parents, values=values, branchvalues="total",
                               marker={"colors": colors}, hovertext=hover, hoverinfo="text"))
    fig.update_layout(margin={"t": 40, "l": 0, "r": 0, "b": 0}, title=title or "treemap of the sequences")
    return fig


def sankey_figure(db, max_steps: int = 5, top: int = 8, title: str | None = None):
    """Interactive Sankey diagram of the first steps (``"$"`` = the sequence ended)."""
    from collections import Counter

    from .measures import END

    go = _go()
    rows = []
    for s in db:
        toks = [db.label(e[0]) if len(e) == 1 else "(" + ",".join(db.label(i) for i in e) + ")" for e in s[:max_steps]]
        if len(toks) < max_steps:
            toks.append(END)
        rows.append(toks)
    keep = [set(k for k, _ in Counter(r[t] for r in rows if len(r) > t).most_common(top)) | {END} for t in range(max_steps)]
    node_ix, labels, colors = {}, [], []
    cols = db_colors(db, top=20)

    def node(t, k):
        k = k if k in keep[t] else "other"
        key = (t, k)
        if key not in node_ix:
            node_ix[key] = len(labels)
            labels.append(f"{k}")
            colors.append("#FFFFFF" if k == END else cols.get(k, OTHER))
        return node_ix[key]

    links = Counter()
    for r in rows:
        for t in range(len(r) - 1):
            links[(node(t, r[t]), node(t + 1, r[t + 1]))] += 1
    src, dst, val = zip(*[(a, b, c) for (a, b), c in links.items()], strict=True) if links else ((), (), ())
    fig = go.Figure(go.Sankey(node={"label": labels, "color": colors, "pad": 12, "thickness": 14},
                              link={"source": list(src), "target": list(dst), "value": list(val)}))
    fig.update_layout(title=title or "Sankey diagram of the first steps", margin={"t": 40, "l": 10, "r": 10, "b": 10})
    return fig


def network_figure(G: nx.Graph, color: str | None = None, size: str | None = "support", hover: list | None = None,
                   title: str | None = None, seed: int = 0):
    """Plotly drawing of any networkx graph (coordinates from ``x``/``y`` or a spring layout)."""
    go = _go()
    if all("x" in d for _, d in G.nodes(data=True)):
        pos = {v: (d["x"], d["y"]) for v, d in G.nodes(data=True)}
    else:
        pos = nx.spring_layout(G, seed=seed)
    ex, ey = [], []
    for a, b in G.edges():
        ex += [pos[a][0], pos[b][0], None]
        ey += [pos[a][1], pos[b][1], None]
    nodes = list(G)
    if color and all(color in G.nodes[v] for v in nodes):
        vals = [G.nodes[v][color] for v in nodes]
        if all(isinstance(x, (int, float)) for x in vals):
            mcol = vals
            marker = {"color": mcol, "colorscale": "Blues", "showscale": True, "colorbar": {"title": color}}
        else:
            cm = item_colors(list(dict.fromkeys(vals)), top=14)
            marker = {"color": [cm[x] for x in vals]}
    else:
        marker = {"color": "#285780"}
    if size and all(size in G.nodes[v] for v in nodes):
        s = np.asarray([G.nodes[v][size] for v in nodes], dtype=float)
        marker["size"] = 8 + 30 * np.sqrt(s / s.max()) if s.max() > 0 else 10
    text = hover or [f"{v}<br>" + "<br>".join(f"{k}: {d[k]:.3g}" if isinstance(d[k], float) else f"{k}: {d[k]}"
                                              for k in d if k not in ("x", "y", "index")) for v, d in G.nodes(data=True)]
    fig = go.Figure([
        go.Scatter(x=ex, y=ey, mode="lines", line={"width": 0.6, "color": "#B8C2CC"}, hoverinfo="skip"),
        go.Scatter(x=[pos[v][0] for v in nodes], y=[pos[v][1] for v in nodes], mode="markers",
                   marker={**marker, "line": {"width": 0.5, "color": "white"}}, text=text, hoverinfo="text"),
    ])
    fig.update_layout(showlegend=False, title=title, plot_bgcolor="white", margin={"t": 40, "l": 10, "r": 10, "b": 10},
                      xaxis={"visible": False}, yaxis={"visible": False, "scaleanchor": "x"})
    return fig


def nbvfs_figure(model, title: str | None = None):
    """Interactive version of a fitted :class:`~spmviz.NBVFS` map (hover shows the measures)."""
    color = "length" if model.method == "wn" else "start"
    size = "cum_confidence" if model.method == "wn" else "support"
    names = {"wn": "NBVFS-WN", "cm": "NBVFS-CM", "tm": "NBVFS-TM", "fused": "NBVFS fused"}
    return network_figure(model.graph_, color=color, size=size, title=title or names[model.method])


def embedding_figure(ps, similarity="transaction", method: str = "smacof", title: str | None = None):
    """Interactive 2-D map of the patterns from a similarity."""
    from .viz.projections import embed_patterns

    go = _go()
    Y, _, _ = embed_patterns(ps, similarity, method)
    starts = [ps.db.label(i) if ps.db is not None else str(i) for i in ps.start_items()]
    cm = item_colors(list(dict.fromkeys(starts)), top=14)
    text = [f"{lab}<br>support {s}" for lab, s in zip(ps.labels(), ps.support, strict=True)]
    fig = go.Figure(go.Scatter(x=Y[:, 0], y=Y[:, 1], mode="markers", text=text, hoverinfo="text",
                               marker={"size": 6 + 24 * np.sqrt(ps.support / ps.support.max()),
                                       "color": [cm[s] for s in starts], "line": {"width": 0.5, "color": "white"}}))
    fig.update_layout(title=title or f"{method} map of the patterns", plot_bgcolor="white",
                      xaxis={"visible": False}, yaxis={"visible": False, "scaleanchor": "x"})
    return fig


def to_pyvis(G: nx.Graph, height: str = "800px", width: str = "100%", physics: bool = True, color: str | None = None,
             notebook: bool = False):
    """A pyvis network (vis.js) of a graph: drag nodes, zoom, hover tooltips.

    Node size follows ``support`` (or ``count``), color ``color`` (default: the
    pattern length for extension networks), edge width the ``confidence`` or
    ``weight`` attribute.
    """
    from pyvis.network import Network

    net = Network(height=height, width=width, directed=G.is_directed(), notebook=notebook, cdn_resources="remote")
    vals = [d.get("support", d.get("count", 1)) for _, d in G.nodes(data=True)]
    vmax = max(vals) if vals else 1
    key = color or ("length" if all("length" in d for _, d in G.nodes(data=True)) else None)
    if key and all(isinstance(d.get(key), (int, float)) for _, d in G.nodes(data=True)):
        hi = max(d[key] for _, d in G.nodes(data=True)) or 1
        import matplotlib.colors as mcolors

        cmap = {v: mcolors.to_hex(BRAND_SEQ(0.25 + 0.75 * d[key] / hi)) for v, d in G.nodes(data=True)}
    elif key:
        cm = item_colors(list(dict.fromkeys(d.get(key) for _, d in G.nodes(data=True))), top=14)
        cmap = {v: cm[d.get(key)] for v, d in G.nodes(data=True)}
    else:
        cmap = {v: "#285780" for v in G}
    for v, d in G.nodes(data=True):
        s = d.get("support", d.get("count", 1))
        title = "\n".join(f"{k}: {d[k]:.3g}" if isinstance(d[k], float) else f"{k}: {d[k]}" for k in d if k not in ("x", "y"))
        kw = {"x": float(d["x"]) * 400, "y": -float(d["y"]) * 400} if ("x" in d and not physics) else {}
        net.add_node(str(v), label=str(d.get("added", v)) if d.get("length", 1) > 1 else str(v), title=f"{v}\n{title}",
                     value=float(s) / vmax * 30 + 5, color=cmap[v], **kw)
    for a, b, d in G.edges(data=True):
        w = float(d.get("confidence", d.get("weight", 1.0)))
        net.add_edge(str(a), str(b), value=w, title=", ".join(f"{k}: {d[k]:.3g}" if isinstance(d[k], float) else f"{k}: {d[k]}" for k in d))
    net.toggle_physics(physics)
    return net
