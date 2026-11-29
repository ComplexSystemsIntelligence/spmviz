"""Graphs built from sequence databases and pattern sets.

Every builder returns a :class:`networkx.DiGraph` (or ``Graph``) whose node and
edge attributes are plain scalars, so that it can be written to GraphML, GEXF,
GML, JSON or Cytoscape without loss (see :mod:`spmviz.io`).
"""

from __future__ import annotations

from collections import Counter, defaultdict

import networkx as nx
import numpy as np

from .data import SequenceDatabase, find_occurrence, is_subpattern
from .measures import END, entropy
from .patterns import PatternSet

__all__ = [
    "START",
    "confidence_matrix",
    "double_tree",
    "extension_network",
    "higher_order_network",
    "item_graph",
    "pattern_communities",
    "pattern_lattice",
    "prefix_tree",
    "similarity_graph",
    "similarity_matrix",
    "sublogs",
    "transition_graph",
    "transitive_confidence",
]

START = "▶"
ROOT = "∅"


def _tok(e: tuple, labels=None) -> str:
    lab = (lambda i: str(labels.get(i, i))) if labels else str
    return lab(e[0]) if len(e) == 1 else "(" + ",".join(lab(i) for i in e) + ")"


# ---------------------------------------------------------------------------
# NBVFS building blocks (Bántay & Abonyi, 2024)
# ---------------------------------------------------------------------------
def extension_network(
    ps: PatternSet,
    weight: str = "confidence",
    start_items=None,
    min_confidence: float = 0.0,
    root: bool = False,
) -> nx.DiGraph:
    """Weighted extension network of frequent sequences (NBVFS-WN).

    Nodes are the patterns, an edge joins every pattern to its one-item
    extensions; the edge weight is the extension confidence
    :math:`c(\\varphi_j)=\\sigma(\\varphi_j)/\\sigma(\\varphi_i)` (``weight="confidence"``,
    the definition of the paper) or the cumulative confidence of the child
    (``weight="cumulative"``, as in the reference implementation).

    Parameters
    ----------
    ps : PatternSet
    weight : {"confidence", "cumulative"}
    start_items : item or list, optional
        Keep the trees of these first items only (the filter of the paper).
    min_confidence : float
        Drop edges (and the subtrees below them) with a lower confidence.
    root : bool
        Add a virtual root ``"∅"`` linked to the single items.

    Returns
    -------
    networkx.DiGraph
        Node attributes: ``label``, ``support``, ``rel_support``, ``length``,
        ``confidence``, ``cum_confidence``, ``start``, ``added``, ``index``;
        edge attributes: ``confidence``, ``cum_confidence``, ``weight``, ``added``.
    """
    if start_items is not None:
        ps = ps.filter(starts_with=start_items)
    labels = ps.labels()
    conf, cum = ps.confidence(), ps.cum_confidence()
    rel = ps.rel_support if ps.n_sequences else np.full(len(ps), np.nan)
    lab = ps.db.label if ps.db is not None else str
    G = nx.DiGraph(name="extension network", weight=weight)
    starts, added = ps.start_items(), ps.last_items()
    for k in range(len(ps)):
        G.add_node(labels[k], label=labels[k], support=int(ps.support[k]), rel_support=float(rel[k]),
                   length=int(ps.lengths[k]), confidence=float(conf[k]), cum_confidence=float(cum[k]),
                   start=lab(starts[k]), added=lab(added[k]), index=k)
    par = ps.parents()
    keep = np.ones(len(ps), dtype=bool)
    for k in np.argsort(ps.lengths, kind="stable"):
        j = par[k]
        if j < 0:
            continue
        if not keep[j] or conf[k] < min_confidence:
            keep[k] = False
            continue
        w = conf[k] if weight == "confidence" else cum[k]
        G.add_edge(labels[j], labels[k], confidence=float(conf[k]), cum_confidence=float(cum[k]),
                   weight=float(w), added=lab(added[k]))
    G.remove_nodes_from([labels[k] for k in np.flatnonzero(~keep)])
    if root:
        G.add_node(ROOT, label=ROOT, support=int(ps.n_sequences or 0), rel_support=1.0, length=0,
                   confidence=1.0, cum_confidence=1.0, start="", added="", index=-1)
        for k in np.flatnonzero((par < 0) & keep):
            G.add_edge(ROOT, labels[k], confidence=float(rel[k]), cum_confidence=float(rel[k]),
                       weight=float(rel[k]), added=lab(added[k]))
    return G


def confidence_matrix(ps: PatternSet, weight: str = "confidence") -> np.ndarray:
    """Confidence adjacency :math:`\\mathbf{A}`: :math:`a_{ij}` is the weight of the extension :math:`\\varphi_i\\to\\varphi_j`."""
    A = np.zeros((len(ps), len(ps)))
    par = ps.parents()
    w = ps.confidence() if weight == "confidence" else ps.cum_confidence()
    for k, j in enumerate(par):
        if j >= 0:
            A[j, k] = w[k]
    return A


def transitive_confidence(A: np.ndarray, symmetric: bool = True) -> np.ndarray:
    """Max-product transitive closure :math:`\\mathbf{A}^{*}` (NBVFS-CM).

    The similarity of two patterns that are not adjacent is the largest product
    of confidences along a path between them; with ``symmetric=True`` the
    extension network is treated as undirected (``max(A, A.T)``), as in the
    paper. One Floyd–Warshall pass in the (max, ×) semiring gives the closure
    because all weights lie in [0, 1].
    """
    S = np.maximum(A, A.T) if symmetric else A.copy()
    S = S.astype(float)
    for k in range(S.shape[0]):
        S = np.maximum(S, np.outer(S[:, k], S[k, :]))
    np.fill_diagonal(S, 1.0)
    return S


def similarity_matrix(ps: PatternSet, similarity="transaction", **kw) -> np.ndarray:
    """A pattern similarity by name: ``"transaction"`` (Jaccard), ``"confidence"`` (closure),
    ``"content"`` (LCS), or a precomputed square array."""
    from .measures import content_similarity, transaction_similarity

    if isinstance(similarity, np.ndarray):
        return similarity
    if similarity == "transaction":
        return transaction_similarity(ps, kw.get("measure", "jaccard"))
    if similarity == "confidence":
        return transitive_confidence(confidence_matrix(ps, kw.get("weight", "confidence")))
    if similarity == "content":
        return content_similarity(ps, kw.get("measure", "lcs"))
    raise ValueError(f"unknown similarity {similarity!r}")


# ---------------------------------------------------------------------------
# trees of raw sequences
# ---------------------------------------------------------------------------
def prefix_tree(
    db: SequenceDatabase,
    max_depth: int | None = None,
    min_count: int = 1,
    anchor=None,
    direction: str = "forward",
    with_end: bool = True,
) -> nx.DiGraph:
    """Trie of the sequences (the aggregation behind sunbursts, icicles, LifeFlow and word trees).

    Parameters
    ----------
    db : SequenceDatabase
    max_depth : int, optional
    min_count : int
        Prune nodes passed by fewer sequences.
    anchor : pattern, optional
        Start every sequence at the end (``direction="forward"``) or the start
        (``"backward"``) of the first occurrence of this pattern; sequences
        without it are skipped. This gives the two halves of a word tree.
    direction : {"forward", "backward"}
    with_end : bool
        Count the sequences that end at each node (``n_end``).

    Returns
    -------
    networkx.DiGraph
        Rooted at ``"∅"``; node attributes ``item`` (token), ``depth``, ``count``,
        ``n_end``, ``path`` (text), ``mean_time`` (elapsed time from the anchor
        or the start, element index units without timestamps) and ``entropy`` of
        the continuation at the node (bits, end included).
    """
    pat = db.pattern(anchor) if anchor is not None else None
    G = nx.DiGraph(name="prefix tree")
    G.add_node(ROOT, item=ROOT, depth=0, count=0, n_end=0, path="", mean_time=0.0, _t=[])
    for k, s in enumerate(db):
        t = db.times[k] if db.times is not None else np.arange(len(s), dtype=float)
        if pat is not None:
            occ = find_occurrence(s, pat)
            if occ is None:
                continue
            if direction == "forward":
                seq, tt, t0 = s[occ[-1] + 1:], t[occ[-1] + 1:], t[occ[-1]]
            else:
                seq, tt, t0 = s[: occ[0]][::-1], t[: occ[0]][::-1], t[occ[0]]
        else:
            seq, tt, t0 = (s, t, t[0] if len(s) else 0.0) if direction == "forward" else (s[::-1], t[::-1], t[-1] if len(s) else 0.0)
        node = ROOT
        G.nodes[ROOT]["count"] += 1
        depth = 0
        for e, te in zip(seq, tt, strict=True):
            if max_depth is not None and depth >= max_depth:
                break
            depth += 1
            tok = _tok(e, db.labels)
            child = f"{node}/{tok}" if node != ROOT else tok
            if child not in G:
                G.add_node(child, item=tok, depth=depth, count=0, n_end=0,
                           path=(G.nodes[node]["path"] + " → " + tok) if node != ROOT else tok, _t=[])
                G.add_edge(node, child)
            G.nodes[child]["count"] += 1
            G.nodes[child]["_t"].append(abs(float(te - t0)))
            node = child
        else:
            if with_end:
                G.nodes[node]["n_end"] += 1
            continue
    # prune
    drop = [v for v, d in G.nodes(data=True) if v != ROOT and d["count"] < min_count]
    G.remove_nodes_from(drop)
    for v, d in G.nodes(data=True):
        ts = d.pop("_t")
        d["mean_time"] = float(np.mean(ts)) if ts else 0.0
        outs = [G.nodes[c]["count"] for c in G.successors(v)] + ([d["n_end"]] if d["n_end"] else [])
        d["entropy"] = entropy(outs) if sum(outs) else 0.0
    return G


def double_tree(db: SequenceDatabase, anchor, max_depth: int = 4, min_count: int = 1):
    """Predecessor and successor trees of a pivot pattern (word tree / double tree).

    Returns ``(before, after)``: two prefix trees of the reversed left contexts
    and of the right contexts of the first occurrence of ``anchor`` (Wattenberg &
    Viégas, 2008; Culy & Lyding, 2010; Krause et al., 2023).
    """
    return (prefix_tree(db, max_depth, min_count, anchor, "backward"),
            prefix_tree(db, max_depth, min_count, anchor, "forward"))


# ---------------------------------------------------------------------------
# transition (directly-follows) graph
# ---------------------------------------------------------------------------
def transition_graph(db: SequenceDatabase, min_count: int = 1, start_end: bool = True,
                     self_loops: bool = True) -> nx.DiGraph:
    """Directly-follows graph (first-order transitions; process mining DFG, Markov chain).

    Edge ``a → b`` counts the pairs of consecutive elements with ``a`` in the first
    and ``b`` in the second (an element with several items contributes all pairs).
    With ``start_end`` the artificial nodes ``"▶"`` and ``"$"`` mark the first and
    last elements. Edge attributes: ``count``, ``probability`` (row-normalized),
    ``n_sequences`` (sequences containing the transition); node attributes:
    ``count`` (occurrences), ``n_sequences``.
    """
    edges: Counter = Counter()
    eseq: Counter = Counter()
    nodes: Counter = Counter()
    nseq: Counter = Counter()
    for s in db:
        seen_e, seen_n = set(), set()
        prev = [START] if start_end else []
        if start_end and len(s):
            nodes[START] += 1
            seen_n.add(START)
        for e in s:
            cur = [db.label(i) for i in e]
            for b in cur:
                nodes[b] += 1
                seen_n.add(b)
                for a in prev:
                    if a == b and not self_loops:
                        continue
                    edges[(a, b)] += 1
                    seen_e.add((a, b))
            prev = cur
        if start_end and len(s):
            for a in prev:
                edges[(a, END)] += 1
                seen_e.add((a, END))
            nodes[END] += 1
            seen_n.add(END)
        eseq.update(seen_e)
        nseq.update(seen_n)
    G = nx.DiGraph(name="transition graph")
    for v, c in nodes.items():
        G.add_node(v, label=v, count=int(c), n_sequences=int(nseq[v]))
    out: Counter = Counter()
    for (a, _b), c in edges.items():
        out[a] += c
    for (a, b), c in edges.items():
        if c >= min_count:
            G.add_edge(a, b, count=int(c), probability=c / out[a], n_sequences=int(eseq[(a, b)]), weight=float(c))
    return G


# ---------------------------------------------------------------------------
# lattice, similarity graphs, communities
# ---------------------------------------------------------------------------
def pattern_lattice(ps: PatternSet) -> nx.DiGraph:
    """Hasse diagram of the containment order: ``p → q`` when ``q`` has one item more and contains ``p``."""
    labels = ps.labels()
    L = ps.lengths
    G = nx.DiGraph(name="pattern lattice")
    for k in range(len(ps)):
        G.add_node(labels[k], label=labels[k], support=int(ps.support[k]), length=int(L[k]), index=k)
    by_len = defaultdict(list)
    for k, length in enumerate(L):
        by_len[int(length)].append(k)
    pats = ps.patterns
    for length, ks in by_len.items():
        for b in by_len.get(length + 1, []):
            for a in ks:
                if is_subpattern(pats[a], pats[b]):
                    G.add_edge(labels[a], labels[b], weight=float(ps.support[b] / ps.support[a]))
    return G


def similarity_graph(ps: PatternSet, similarity="transaction", threshold: float | None = None,
                     knn: int | None = 5, **kw) -> nx.Graph:
    """Undirected graph of similar patterns (kNN and/or threshold on a similarity)."""
    S = similarity_matrix(ps, similarity, **kw)
    labels = ps.labels()
    G = nx.Graph(name="pattern similarity graph")
    for k in range(len(ps)):
        G.add_node(labels[k], label=labels[k], support=int(ps.support[k]), length=int(ps.lengths[k]), index=k)
    N = len(ps)
    for i in range(N):
        row = S[i].copy()
        row[i] = -np.inf
        cand = np.argsort(-row)[:knn] if knn else np.arange(N)
        for j in cand:
            if j == i or row[j] <= 0:
                continue
            if threshold is not None and row[j] < threshold:
                continue
            G.add_edge(labels[i], labels[j], weight=float(S[i, j]))
    return G


def pattern_communities(ps: PatternSet, similarity="transaction", knn: int | None = 8,
                        threshold: float | None = None, resolution: float = 1.0, seed: int = 0, **kw):
    """Groups of patterns that tend to occur in the same sequences (sub-processes).

    Louvain communities (Blondel et al., 2008) of the similarity graph. With the
    transaction similarity, a community gathers patterns supported by the same
    traces: the events of a sub-process running in parallel with others, the
    question that motivated the NBVFS-TM map.

    Returns
    -------
    labels : numpy.ndarray
        Community of every pattern (0 = largest).
    modularity : float
    graph : networkx.Graph
        The similarity graph with a ``community`` node attribute.
    """
    G = similarity_graph(ps, similarity, threshold, knn, **kw)
    comms = nx.community.louvain_communities(G, weight="weight", resolution=resolution, seed=seed)
    comms = sorted(comms, key=lambda c: (-len(c), min(G.nodes[v]["index"] for v in c)))
    lab = np.zeros(len(ps), dtype=int)
    for c, members in enumerate(comms):
        for v in members:
            lab[G.nodes[v]["index"]] = c
            G.nodes[v]["community"] = c
    mod = nx.community.modularity(G, comms, weight="weight") if G.number_of_edges() else 0.0
    return lab, float(mod), G


def sublogs(ps: PatternSet, labels) -> dict:
    """The sequences supporting the patterns of each group: one sub-database per community."""
    out = {}
    for c in np.unique(labels):
        idx = np.unique(np.concatenate([ps.sids[k] for k in np.flatnonzero(labels == c)]))
        out[int(c)] = ps.db.subset(idx)
    return out


def item_graph(ps: PatternSet, min_support: int | None = None) -> nx.DiGraph:
    """Items as nodes, ``a → b`` weighted by the support of the 2-pattern ⟨a b⟩ (eventually-follows)."""
    lab = ps.db.label if ps.db is not None else str
    G = nx.DiGraph(name="item graph")
    for k, p in enumerate(ps.patterns):
        if len(p) == 1 and len(p[0]) == 1:
            G.add_node(lab(p[0][0]), label=lab(p[0][0]), support=int(ps.support[k]))
    for k, p in enumerate(ps.patterns):
        if len(p) == 2 and len(p[0]) == 1 and len(p[1]) == 1:
            if min_support is None or ps.support[k] >= min_support:
                G.add_edge(lab(p[0][0]), lab(p[1][0]), support=int(ps.support[k]),
                           confidence=float(ps.confidence()[k]), weight=float(ps.support[k]))
    return G


# ---------------------------------------------------------------------------
# pattern-induced higher-order network
# ---------------------------------------------------------------------------
def _kld(p: dict, q: dict) -> float:
    tot_p, tot_q = sum(p.values()), sum(q.values())
    d = 0.0
    for k, v in p.items():
        if v <= 0:
            continue
        pk = v / tot_p
        qk = q.get(k, 0) / tot_q if tot_q else 0
        if qk <= 0:
            return np.inf
        d += pk * np.log2(pk / qk)
    return d


def higher_order_network(db: SequenceDatabase, max_order: int = 3, min_support: int = 5,
                         threshold: float | None = None, include_end: bool = False) -> nx.DiGraph:
    """Variable-order network of the sequences (BuildHON; Xu, Wickramarathne & Chawla, 2016).

    A first-order transition graph forgets where a walker came from. Here a
    node may carry history: ``"c|a.b"`` is item ``c`` reached after ``a`` then
    ``b``. A longer context is kept only when its continuation distribution
    differs from that of the shorter context more than the threshold
    :math:`k/\\log_2(1+\\sigma)` (order :math:`k`, support :math:`\\sigma` of the
    context; Kullback–Leibler divergence in bits), or a fixed ``threshold``.
    Memory nodes thus mark the frequent sequences whose continuation cannot be
    told from the last event alone.

    Returns
    -------
    networkx.DiGraph
        Node attributes ``item``, ``history``, ``order``, ``count``, ``entropy``;
        edge attributes ``count``, ``probability``.
    """
    seqs = [[_tok(e, db.labels) for e in s] for s in db]
    counts: dict = defaultdict(Counter)
    for s in seqs:
        L = len(s)
        for i in range(L):
            nxt = s[i + 1] if i + 1 < L else (END if include_end else None)
            if nxt is None:
                continue
            for k in range(1, max_order + 1):
                if i - k + 1 < 0:
                    break
                counts[tuple(s[i - k + 1: i + 1])][nxt] += 1
    kept = set()

    def thr(ctx):
        if threshold is not None:
            return threshold
        return len(ctx) / np.log2(1 + sum(counts[ctx].values()))

    ext_index: dict = defaultdict(list)
    for c in counts:
        if len(c) > 1:
            ext_index[c[1:]].append(c)

    def extend_fast(valid, curr):
        if len(curr) >= max_order:
            return
        for ctx in ext_index.get(curr, ()):
            dist = counts[ctx]
            if sum(dist.values()) < min_support:
                continue
            if _kld(dist, counts[valid]) > thr(ctx):
                kept.add(ctx)
                extend_fast(ctx, ctx)
            else:
                extend_fast(valid, ctx)

    firsts = [c for c in counts if len(c) == 1]
    for c in firsts:
        kept.add(c)
        extend_fast(c, c)

    def node_name(ctx):
        return ctx[-1] if len(ctx) == 1 else f"{ctx[-1]}|{'.'.join(ctx[:-1])}"

    def target(ctx_plus):
        c = ctx_plus
        while c and c not in kept:
            c = c[1:]
        return c

    G = nx.DiGraph(name="higher-order network")
    for ctx in kept:
        dist = counts[ctx]
        G.add_node(node_name(ctx), item=ctx[-1], history=".".join(ctx[:-1]), order=len(ctx),
                   count=int(sum(dist.values())), entropy=entropy(list(dist.values())))
    for ctx in kept:
        dist = counts[ctx]
        tot = sum(dist.values())
        for y, c in dist.items():
            if y == END:
                tgt = (END,)
                if END not in G:
                    G.add_node(END, item=END, history="", order=1, count=0, entropy=0.0)
            else:
                tgt = target(ctx + (y,))
                if not tgt:
                    tgt = (y,)
                if node_name(tgt) not in G:
                    G.add_node(node_name(tgt), item=tgt[-1], history=".".join(tgt[:-1]), order=len(tgt),
                               count=0, entropy=0.0)
            G.add_edge(node_name(ctx), node_name(tgt) if tgt != (END,) else END,
                       count=int(c), probability=c / tot, weight=float(c))
    return G

