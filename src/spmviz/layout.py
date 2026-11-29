"""Deterministic layouts for trees, forests and layered graphs."""

from __future__ import annotations

from collections import defaultdict, deque

import networkx as nx
import numpy as np

__all__ = ["layered_layout", "radial_tree_layout", "tree_layout"]

_VROOT = "__virtual_root__"


def _rooted(G: nx.DiGraph, root=None):
    roots = [v for v in G if G.in_degree(v) == 0] if root is None else [root]
    if len(roots) == 1:
        return G, roots[0], False
    H = G.copy()
    H.add_node(_VROOT)
    for r in roots:
        H.add_edge(_VROOT, r)
    return H, _VROOT, True


def _as_tree(T: nx.DiGraph, r) -> nx.DiGraph:
    if T.number_of_nodes() > 1 and not nx.is_tree(T.to_undirected()):
        B = nx.bfs_tree(T, r)
        nx.set_node_attributes(B, {v: dict(T.nodes[v]) for v in B})
        return B
    return T


def _weights(T: nx.DiGraph, root, weight):
    w = {}

    def rec(v):
        ch = list(T.successors(v))
        if not ch:
            w[v] = float(T.nodes[v].get(weight, 1.0)) if weight else 1.0
        else:
            w[v] = sum(rec(c) for c in ch)
            if weight:
                w[v] = max(w[v], float(T.nodes[v].get(weight, 0.0)) or w[v])
        return w[v]

    rec(root)
    return w


def _children(T, v, order, weights):
    ch = list(T.successors(v))
    if order == "weight":
        ch.sort(key=lambda c: (-weights[c], str(c)))
    elif order == "label":
        ch.sort(key=str)
    return ch


def radial_tree_layout(G: nx.DiGraph, root=None, weight: str | None = None, order: str = "weight",
                       start_angle: float = 90.0) -> dict:
    """Concentric layout: the root in the center, depth ``d`` on the circle of radius ``d``.

    Every subtree receives an angular sector proportional to its number of leaves
    (or to the sum of the ``weight`` attribute of its leaves), so heavy branches
    get room. A forest is placed around a virtual center (the layout of the
    NBVFS-WN *circle* view, with the starting events on the first ring).
    """
    T, r, virtual = _rooted(G, root)
    T = _as_tree(T, r)
    weights = _weights(T, r, weight)
    pos = {}
    depth = {r: 0}

    def place(v, a0, a1):
        ang = np.deg2rad(start_angle) - (a0 + a1) / 2
        d = depth[v]
        pos[v] = (d * np.cos(ang), d * np.sin(ang))
        ch = _children(T, v, order, weights)
        tot = sum(weights[c] for c in ch) or 1.0
        a = a0
        for c in ch:
            span = (a1 - a0) * weights[c] / tot
            depth[c] = d + 1
            place(c, a, a + span)
            a += span

    place(r, 0.0, 2 * np.pi)
    if virtual:
        pos.pop(_VROOT)
    return {v: np.asarray(p) for v, p in pos.items() if v in G}


def tree_layout(G: nx.DiGraph, root=None, weight: str | None = None, order: str = "weight",
                orient: str = "top", level_gap: float = 1.0) -> dict:
    """Layered tree layout (tidy): leaves on a line, parents centered over their children.

    ``orient`` is ``"top"`` (root on top, the NBVFS-WN *hierarchical* view) or
    ``"left"`` (root on the left, as in word trees and icicles).
    """
    T, r, virtual = _rooted(G, root)
    T = _as_tree(T, r)
    weights = _weights(T, r, weight)
    pos = {}
    cursor = [0.0]

    def place(v, d):
        ch = _children(T, v, order, weights)
        if not ch:
            x = cursor[0] + weights[v] / 2
            cursor[0] += weights[v]
        else:
            xs = [place(c, d + 1) for c in ch]
            x = (xs[0] + xs[-1]) / 2
        pos[v] = (x, -d * level_gap)
        return x

    place(r, 0)
    if virtual:
        pos.pop(_VROOT)
        pos = {v: (x, y + level_gap) for v, (x, y) in pos.items()}
    tot = cursor[0] or 1.0
    dmax = max((-y for _, y in pos.values()), default=1.0) or 1.0
    out = {}
    for v, (x, y) in pos.items():
        if v not in G:
            continue
        x, y = x / tot, y / dmax  # both axes normalized to [0, 1]
        out[v] = np.array([x, y]) if orient == "top" else np.array([-y, 1 - x])
    return out


def layered_layout(G: nx.DiGraph, layer: str | dict | None = None, sweeps: int = 8, orient: str = "left",
                   sources=None) -> dict:
    """Layered (Sugiyama-style) layout with barycentric crossing reduction.

    Parameters
    ----------
    G : networkx graph
    layer : str or dict, optional
        Node attribute (or mapping) giving the layer; by default the BFS distance
        from ``sources`` (nodes without predecessors, or the start node ``"▶"``).
    sweeps : int
        Down/up sweeps of the barycenter heuristic.
    orient : {"left", "top"}
    """
    if isinstance(layer, str):
        lay = {v: int(d[layer]) for v, d in G.nodes(data=True)}
    elif isinstance(layer, dict):
        lay = {v: int(layer[v]) for v in G}
    else:
        if sources is None:
            sources = ["▶"] if "▶" in G else [v for v in G if G.in_degree(v) == 0] if G.is_directed() else []
            if not sources:
                sources = [max(G, key=lambda v: G.degree(v))]
        lay = {}
        dq = deque()
        for s in sources:
            lay[s] = 0
            dq.append(s)
        nb = G.successors if G.is_directed() else G.neighbors
        while dq:
            v = dq.popleft()
            for w in nb(v):
                if w not in lay:
                    lay[w] = lay[v] + 1
                    dq.append(w)
        mx = max(lay.values(), default=0)
        for v in G:
            lay.setdefault(v, mx + 1)
    layers = defaultdict(list)
    for v, k in lay.items():
        layers[k].append(v)
    keys = sorted(layers)
    for k in keys:
        layers[k].sort(key=str)
    U = G.to_undirected() if G.is_directed() else G
    pos_in = {v: i for k in keys for i, v in enumerate(layers[k])}
    for s in range(sweeps):
        seq = keys[1:] if s % 2 == 0 else keys[-2::-1]
        for k in seq:
            ref = k - 1 if s % 2 == 0 else k + 1

            def bary(v, ref=ref):
                nbrs = [pos_in[w] for w in U.neighbors(v) if lay.get(w) == ref]
                return np.mean(nbrs) if nbrs else pos_in[v]

            layers[k].sort(key=bary)
            for i, v in enumerate(layers[k]):
                pos_in[v] = i
    pos = {}
    for k in keys:
        n = len(layers[k])
        for i, v in enumerate(layers[k]):
            y = i - (n - 1) / 2  # unit spacing inside a layer, layers one unit apart
            pos[v] = np.array([k, -y]) if orient == "left" else np.array([y, -k])
    return pos
