"""Network-based visualisation of frequent sequences (NBVFS).

Bántay, L., Abonyi, J. (2024). Network-based visualisation of frequent
sequences. PLOS ONE 19(5): e0301262. https://doi.org/10.1371/journal.pone.0301262

Three maps of a set of frequent sequences:

* **WN** — weighted extension network: nodes are the sequences, edges join
  every sequence to its one-event extensions with the extension confidence as
  weight; *circle* (starting event in the center, rings by length) or
  *hierarchical* (top-down by length) layout.
* **CM** — confidence-based MDS: the confidence adjacency is enriched with
  max-product transitive similarities of non-adjacent sequences and projected by
  metric MDS of :math:`\\mathbf{D}=\\mathbf{1}-\\mathbf{A}^*`.
* **TM** — transaction-based MDS: Jaccard similarity of the supporting
  sequence sets; sequences that occur in the same traces form clusters.

``method="fused"`` adds the fusion of the confidence, transaction and content
similarities (similarity network fusion), answering the paper's call for
combined similarity measures.
"""

from __future__ import annotations

import networkx as nx
import numpy as np
import pandas as pd

from .embedding import fuse_similarities, mds
from .layout import radial_tree_layout, tree_layout
from .measures import content_similarity, transaction_similarity
from .networks import confidence_matrix, extension_network, transitive_confidence
from .patterns import PatternSet

__all__ = ["NBVFS"]


class NBVFS:
    """Network-based visualisation of frequent sequences (WN, CM, TM and fused maps).

    Parameters
    ----------
    method : {"wn", "cm", "tm", "fused"}
    layout : {"circle", "hierarchical", "spring"}
        Layout of the weighted network (``method="wn"``).
    weight : {"confidence", "cumulative"}
        Edge weight: extension confidence (paper) or cumulative confidence of the
        child (reference implementation).
    mds : {"smacof", "classical", "sklearn", "umap", "tsne"}
        Projection of the CM, TM and fused maps.
    similarity_weights : tuple of 3 floats, optional
        Weights of the confidence, transaction and content similarities of the
        fused map (``None``: similarity network fusion).
    start_items : item or list, optional
        Restrict the pattern set to sequences starting with these events before fitting.
    min_confidence : float
        WN: drop extensions (and their subtrees) with lower confidence.
    random_state : int

    Attributes
    ----------
    patterns_ : PatternSet
    graph_ : networkx.DiGraph
        Extension network with node coordinates ``x``, ``y``.
    coordinates_ : numpy.ndarray of shape (n_patterns, 2)
        Map coordinates in the order of ``patterns_`` (NaN for nodes removed by ``min_confidence``).
    similarity_ : numpy.ndarray or None
        The similarity that was projected (CM, TM, fused).
    stress_ : float or None
        Normalized stress of the MDS projection.

    Examples
    --------
    >>> import spmviz as sv
    >>> db = sv.SequenceDatabase(["abcd", "abce", "abd", "acd", "bcd"])
    >>> ps = sv.mine(db, 0.4)
    >>> wn = NBVFS("wn").fit(ps)
    >>> wn.graph_.number_of_edges() == len(ps) - len(ps.roots())
    True
    >>> tm = NBVFS("tm").fit(ps)
    >>> tm.coordinates_.shape
    (14, 2)
    """

    def __init__(self, method: str = "wn", layout: str = "circle", weight: str = "confidence",
                 mds: str = "smacof", similarity_weights=None, start_items=None,
                 min_confidence: float = 0.0, random_state: int = 0):
        self.method = method
        self.layout = layout
        self.weight = weight
        self.mds = mds
        self.similarity_weights = similarity_weights
        self.start_items = start_items
        self.min_confidence = min_confidence
        self.random_state = random_state

    # scikit-learn style parameter access
    def get_params(self, deep: bool = True) -> dict:
        return {k: getattr(self, k) for k in ("method", "layout", "weight", "mds", "similarity_weights",
                                              "start_items", "min_confidence", "random_state")}

    def set_params(self, **params) -> NBVFS:
        for k, v in params.items():
            if k not in self.get_params():
                raise ValueError(f"unknown parameter {k!r}")
            setattr(self, k, v)
        return self

    def __repr__(self) -> str:
        return f"NBVFS(method={self.method!r}, layout={self.layout!r}, weight={self.weight!r})"

    # ------------------------------------------------------------------
    def fit(self, ps: PatternSet) -> NBVFS:
        """Build the network and its coordinates."""
        if self.method not in ("wn", "cm", "tm", "fused"):
            raise ValueError("method must be 'wn', 'cm', 'tm' or 'fused'")
        if self.start_items is not None:
            ps = ps.filter(starts_with=self.start_items)
        if len(ps) == 0:
            raise ValueError("the pattern set is empty")
        self.patterns_ = ps
        G = extension_network(ps, self.weight, min_confidence=self.min_confidence if self.method == "wn" else 0.0)
        labels = ps.labels()
        self.similarity_ = None
        self.stress_ = None
        if self.method == "wn":
            if self.layout == "circle":
                pos = radial_tree_layout(G)
            elif self.layout == "hierarchical":
                pos = tree_layout(G, orient="top")
            elif self.layout == "spring":
                U = G.to_undirected()
                pos = nx.spring_layout(U, weight="weight", seed=self.random_state)
            else:
                raise ValueError("layout must be 'circle', 'hierarchical' or 'spring'")
            Y = np.array([pos.get(lab, (np.nan, np.nan)) for lab in labels], dtype=float)
        else:
            if self.method == "cm":
                S = transitive_confidence(confidence_matrix(ps, self.weight))
            elif self.method == "tm":
                S = transaction_similarity(ps, "jaccard")
            else:
                sims = [transitive_confidence(confidence_matrix(ps, self.weight)),
                        transaction_similarity(ps, "jaccard"), content_similarity(ps, "lcs")]
                if self.similarity_weights is None:
                    S = fuse_similarities(sims, method="snf", knn=min(10, max(2, len(ps) // 10)))
                else:
                    S = fuse_similarities(sims, self.similarity_weights, method="mean")
            self.similarity_ = S
            kw = {"random_state": self.random_state} if self.mds in ("sklearn", "umap", "tsne") else {}
            Y, self.stress_ = mds(1.0 - S, self.mds, **kw)
        for k, lab in enumerate(labels):
            if lab in G:
                G.nodes[lab]["x"] = float(Y[k, 0])
                G.nodes[lab]["y"] = float(Y[k, 1])
        G.graph["method"] = self.method
        self.graph_ = G
        self.coordinates_ = Y
        return self

    def _check(self):
        if not hasattr(self, "graph_"):
            raise RuntimeError("call fit() first")

    @property
    def positions_(self) -> dict:
        """Node label → (x, y)."""
        self._check()
        return {v: np.array([d["x"], d["y"]]) for v, d in self.graph_.nodes(data=True) if "x" in d}

    def to_frame(self) -> pd.DataFrame:
        """Pattern table with the map coordinates."""
        self._check()
        df = self.patterns_.to_frame()
        df["x"], df["y"] = self.coordinates_[:, 0], self.coordinates_[:, 1]
        return df

    def plot(self, ax=None, **kw):
        """Draw the map (see :func:`spmviz.viz.plot_nbvfs` for the options)."""
        from .viz.nbvfs import plot_nbvfs

        return plot_nbvfs(self, ax=ax, **kw)

    def to_html(self, path=None, engine: str = "plotly", **kw):
        """Interactive version (plotly figure, or a pyvis page with ``engine="pyvis"``)."""
        from .interactive import nbvfs_figure, to_pyvis

        self._check()
        if engine == "pyvis":
            net = to_pyvis(self.graph_, **kw)
            if path is not None:
                net.write_html(str(path))
            return net
        fig = nbvfs_figure(self, **kw)
        if path is not None:
            fig.write_html(str(path), include_plotlyjs="cdn")
        return fig

    def write(self, path, **kw) -> None:
        """Write the network with coordinates and visual attributes (GEXF, GraphML, JSON, ...)."""
        from .io import write_graph

        self._check()
        write_graph(self.graph_, path, **kw)
