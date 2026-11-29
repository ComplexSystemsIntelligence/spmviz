"""The :class:`PatternSet` container returned by every miner."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Sequence
from typing import Any

import numpy as np
import pandas as pd
import scipy.sparse as sp

from .data import (
    Constraints,
    SequenceDatabase,
    as_pattern,
    format_pattern,
    item_key,
    parent_pattern,
    pattern_items,
    pattern_length,
)

__all__ = ["PatternSet"]


class PatternSet:
    """Frequent sequential patterns with their supports and supporting sequences.

    Parameters
    ----------
    patterns : iterable of patterns
    support : array-like of int
        Absolute supports :math:`\\sigma(\\varphi)`.
    sids : list of array-like, optional
        Indices of the supporting sequences of each pattern.
    n_sequences : int, optional
        Size of the database (taken from ``db`` when given).
    db : SequenceDatabase, optional
        The mined database; needed by analyses that look at the raw sequences.
    params : dict, optional
        Parameters of the mining run (algorithm, thresholds, constraints).

    Examples
    --------
    >>> import spmviz as sv
    >>> db = sv.SequenceDatabase(["abc", "abd", "acd", "bcd"])
    >>> ps = sv.mine(db, min_support=0.5)
    >>> len(ps), ps.support_of("a c")
    (10, 2)
    """

    def __init__(
        self,
        patterns: Iterable,
        support: Sequence[int],
        sids: Sequence | None = None,
        n_sequences: int | None = None,
        db: SequenceDatabase | None = None,
        params: dict | None = None,
    ):
        self._patterns: list[tuple] = [as_pattern(p) for p in patterns]
        self._support = np.asarray(support, dtype=int)
        if len(self._support) != len(self._patterns):
            raise ValueError("support must have one entry per pattern")
        if sids is not None:
            sids = [np.asarray(sorted(s), dtype=int) for s in sids]
            if len(sids) != len(self._patterns):
                raise ValueError("sids must have one entry per pattern")
        self._sids = sids
        self.db = db
        if n_sequences is None:
            n_sequences = len(db) if db is not None else None
        self.n_sequences = n_sequences
        self.params = dict(params or {})
        self._index = {p: k for k, p in enumerate(self._patterns)}
        self._cache: dict[str, Any] = {}

    # -- container protocol -----------------------------------------------------
    def __len__(self) -> int:
        return len(self._patterns)

    def __iter__(self) -> Iterator[tuple]:
        return iter(self._patterns)

    def __contains__(self, p) -> bool:
        return self._resolve(p) in self._index

    def __getitem__(self, key):
        if isinstance(key, (int, np.integer)):
            return self._patterns[int(key)]
        if isinstance(key, slice):
            return self.subset(range(len(self))[key])
        arr = np.asarray(key)
        if arr.dtype == bool:
            return self.subset(np.flatnonzero(arr))
        return self.subset(arr.astype(int))

    def __repr__(self) -> str:
        alg = self.params.get("algorithm", "?")
        ms = self.params.get("min_support")
        return f"PatternSet(n_patterns={len(self)}, algorithm={alg!r}, min_support={ms!r}, n_sequences={self.n_sequences})"

    def _resolve(self, p) -> tuple:
        if self.db is not None:
            return self.db.pattern(p)
        return as_pattern(p)

    # -- basic attributes -----------------------------------------------------------
    @property
    def patterns(self) -> list[tuple]:
        return list(self._patterns)

    @property
    def n_patterns(self) -> int:
        return len(self._patterns)

    @property
    def support(self) -> np.ndarray:
        return self._support.copy()

    @property
    def rel_support(self) -> np.ndarray:
        if not self.n_sequences:
            raise ValueError("n_sequences is unknown")
        return self._support / self.n_sequences

    @property
    def sids(self) -> list[np.ndarray]:
        """Supporting sequence indices of every pattern (computed from ``db`` if missing)."""
        if self._sids is None:
            self._sids = self._compute_sids()
        return self._sids

    @property
    def has_sids(self) -> bool:
        return self._sids is not None

    @property
    def lengths(self) -> np.ndarray:
        return np.array([pattern_length(p) for p in self._patterns], dtype=int)

    @property
    def sizes(self) -> np.ndarray:
        return np.array([len(p) for p in self._patterns], dtype=int)

    @property
    def constraints(self) -> Constraints:
        c = self.params.get("constraints") or {}
        return Constraints(**c) if isinstance(c, dict) else c

    def index_of(self, p) -> int:
        """Position of a pattern in the set (``KeyError`` if absent)."""
        return self._index[self._resolve(p)]

    def support_of(self, p) -> int:
        """Support of a pattern of the set."""
        return int(self._support[self.index_of(p)])

    def _compute_sids(self) -> list[np.ndarray]:
        if self.db is None:
            raise ValueError("supporting sequences are unknown and no database is attached")
        con = self.constraints
        out = []
        for p in self._patterns:
            out.append(np.flatnonzero(self.db.contains(p, con)))
        return out

    # -- labels ---------------------------------------------------------------------
    def label(self, i: int, style: str = "arrow") -> str:
        labels = self.db.labels if self.db is not None else None
        return format_pattern(self._patterns[i], style, labels)

    def labels(self, style: str = "arrow") -> list[str]:
        """Text labels of all patterns (``style`` as in :func:`spmviz.format_pattern`)."""
        return [self.label(i, style) for i in range(len(self))]

    # -- structure: parents, children, chains -----------------------------------------
    def parents(self) -> np.ndarray:
        """Index of the parent :math:`\\pi(\\varphi)` of every pattern (-1 for single items or absent parents)."""
        if "parents" not in self._cache:
            par = np.full(len(self), -1, dtype=int)
            for k, p in enumerate(self._patterns):
                if pattern_length(p) > 1:
                    par[k] = self._index.get(parent_pattern(p), -1)
            self._cache["parents"] = par
        return self._cache["parents"].copy()

    def parent(self, i: int) -> int:
        return int(self.parents()[i])

    def children(self, i: int | None = None):
        """Children (one-item extensions) of pattern ``i``, or the full list of lists."""
        if "children" not in self._cache:
            ch: list[list[int]] = [[] for _ in range(len(self))]
            for k, p in enumerate(self.parents()):
                if p >= 0:
                    ch[p].append(k)
            self._cache["children"] = ch
        ch = self._cache["children"]
        return list(ch[i]) if i is not None else [list(c) for c in ch]

    def roots(self) -> np.ndarray:
        """Patterns without a parent in the set (the frequent single items when prefix-closed)."""
        return np.flatnonzero(self.parents() < 0)

    def start_items(self) -> list:
        """First item of every pattern."""
        return [p[0][0] for p in self._patterns]

    def last_items(self) -> list:
        """Last item of every pattern."""
        return [p[-1][-1] for p in self._patterns]

    def added_items(self) -> list:
        """The item added to the parent (the last item)."""
        return self.last_items()

    def _parent_support(self) -> np.ndarray:
        par = self.parents()
        sup = self._support.astype(float)
        out = np.where(par >= 0, sup[np.maximum(par, 0)], np.nan)
        L = self.lengths
        out[L == 1] = sup[L == 1]
        missing = np.flatnonzero(np.isnan(out))
        if len(missing) and self.db is not None:
            con = self.constraints
            for k in missing:
                out[k] = self.db.support(parent_pattern(self._patterns[k]), con)
        return out

    def confidence(self) -> np.ndarray:
        """Extension confidence :math:`c(\\varphi)=\\sigma(\\varphi)/\\sigma(\\pi(\\varphi))` (1 for single items)."""
        if "confidence" not in self._cache:
            with np.errstate(invalid="ignore", divide="ignore"):
                self._cache["confidence"] = self._support / self._parent_support()
        return self._cache["confidence"].copy()

    def cum_confidence(self) -> np.ndarray:
        """Cumulative confidence :math:`\\sigma(\\varphi)/\\sigma(\\langle y_1\\rangle)`."""
        if "cum_confidence" not in self._cache:
            first = np.empty(len(self), dtype=float)
            con = self.constraints
            for k, p in enumerate(self._patterns):
                q = ((p[0][0],),)
                j = self._index.get(q)
                if j is not None:
                    first[k] = self._support[j]
                elif self.db is not None:
                    first[k] = self.db.support(q, con)
                else:
                    first[k] = np.nan
            self._cache["cum_confidence"] = self._support / first
        return self._cache["cum_confidence"].copy()

    # -- tables ---------------------------------------------------------------------
    def to_frame(self, style: str = "arrow") -> pd.DataFrame:
        """One row per pattern: label, support, relative support, length, confidences, parent."""
        par = self.parents()
        labels = self.labels(style)
        df = pd.DataFrame(
            {
                "pattern": labels,
                "support": self._support,
                "rel_support": self.rel_support if self.n_sequences else np.nan,
                "length": self.lengths,
                "size": self.sizes,
                "confidence": self.confidence(),
                "cum_confidence": self.cum_confidence(),
                "parent": [labels[p] if p >= 0 else "" for p in par],
                "start": [str(self.db.label(i)) if self.db is not None else str(i) for i in self.start_items()],
                "added": [str(self.db.label(i)) if self.db is not None else str(i) for i in self.last_items()],
            }
        )
        return df

    def measures(self, **kwargs) -> pd.DataFrame:
        """All pattern measures (see :func:`spmviz.measures.pattern_measures`)."""
        from .measures import pattern_measures

        return pattern_measures(self, **kwargs)

    # -- selections -------------------------------------------------------------------
    def subset(self, idx: Iterable[int]) -> PatternSet:
        """A new pattern set with the selected patterns (order kept)."""
        idx = [int(i) for i in idx]
        sids = None if self._sids is None else [self._sids[i] for i in idx]
        return PatternSet([self._patterns[i] for i in idx], self._support[idx], sids,
                          self.n_sequences, self.db, self.params)

    def filter(
        self,
        min_support: float | None = None,
        min_length: int | None = None,
        max_length: int | None = None,
        starts_with: Any = None,
        ends_with: Any = None,
        contains: Any = None,
        min_confidence: float | None = None,
        mask: Sequence[bool] | None = None,
    ) -> PatternSet:
        """Select patterns by support, length, first/last item, contained items or confidence.

        ``starts_with``/``ends_with``/``contains`` take an item or a list of items
        (for ``contains`` a pattern, matched as a subpattern).
        """
        from .data import is_subpattern

        keep = np.ones(len(self), dtype=bool) if mask is None else np.asarray(mask, dtype=bool).copy()
        if min_support is not None:
            thr = min_support * self.n_sequences if (isinstance(min_support, float) and min_support <= 1) else min_support
            keep &= self._support >= thr - 1e-9
        L = self.lengths
        if min_length is not None:
            keep &= L >= min_length
        if max_length is not None:
            keep &= L <= max_length
        if starts_with is not None:
            s = set(self._as_items(starts_with))
            keep &= np.array([p[0][0] in s for p in self._patterns], dtype=bool)
        if ends_with is not None:
            s = set(self._as_items(ends_with))
            keep &= np.array([p[-1][-1] in s for p in self._patterns], dtype=bool)
        if contains is not None:
            q = self._resolve(contains)
            keep &= np.array([is_subpattern(q, p) for p in self._patterns], dtype=bool)
        if min_confidence is not None:
            keep &= np.nan_to_num(self.confidence(), nan=0.0) >= min_confidence
        return self.subset(np.flatnonzero(keep))

    def _as_items(self, x) -> list:
        xs = x if isinstance(x, (list, tuple, set, np.ndarray)) else [x]
        if self.db is not None:
            alpha = {str(i): i for i in self.db.alphabet}
            return [alpha.get(str(i), i) for i in xs]
        return list(xs)

    def sort(self, by: str = "support", ascending: bool = False) -> PatternSet:
        """Sorted copy; ``by`` is ``"support"``, ``"length"``, ``"confidence"``, ``"pattern"`` or a measure."""
        if by == "support":
            key = self._support
        elif by == "length":
            key = self.lengths
        elif by == "confidence":
            key = np.nan_to_num(self.confidence())
        elif by == "pattern":
            order = sorted(range(len(self)), key=lambda k: [item_key(i) for i in pattern_items(self._patterns[k])])
            return self.subset(order[::-1] if not ascending else order)
        else:
            key = self.measures()[by].to_numpy()
        order = np.argsort(key if ascending else -key, kind="stable")
        return self.subset(order)

    def top(self, n: int = 20, by: str = "support") -> PatternSet:
        """The ``n`` best patterns by a measure."""
        return self.sort(by)[: min(n, len(self))]

    def prefix_closure(self) -> PatternSet:
        """Add the missing prefixes of every pattern (supports from the database)."""
        if self.db is None:
            raise ValueError("a database is needed to compute the supports of the prefixes")
        pats = list(self._patterns)
        have = set(pats)
        extra = []
        for p in self._patterns:
            q = parent_pattern(p)
            while q and q not in have:
                have.add(q)
                extra.append(q)
                q = parent_pattern(q)
        if not extra:
            return self
        con = self.constraints
        sids = [np.flatnonzero(self.db.contains(q, con)) for q in extra]
        all_sids = list(self.sids) + sids
        sup = list(self._support) + [len(s) for s in sids]
        return PatternSet(pats + extra, sup, all_sids, self.n_sequences, self.db, self.params)

    def closed(self) -> PatternSet:
        """Closed patterns (no super-pattern with the same support)."""
        from .mining.postprocess import closed_mask

        return self.subset(np.flatnonzero(closed_mask(self)))

    def maximal(self) -> PatternSet:
        """Maximal patterns (no frequent super-pattern)."""
        from .mining.postprocess import maximal_mask

        return self.subset(np.flatnonzero(maximal_mask(self)))

    def generators(self) -> PatternSet:
        """Generator patterns (no sub-pattern with the same support)."""
        from .mining.postprocess import generator_mask

        return self.subset(np.flatnonzero(generator_mask(self)))

    # -- matrices ---------------------------------------------------------------------
    def incidence(self, sparse: bool = True):
        """Pattern–sequence incidence matrix :math:`\\mathbf{T}` (patterns in rows)."""
        n = self.n_sequences
        rows = np.concatenate([np.full(len(s), k) for k, s in enumerate(self.sids)]) if len(self) else np.array([], int)
        cols = np.concatenate(self.sids) if len(self) else np.array([], int)
        T = sp.csr_array((np.ones(len(rows), dtype=np.int8), (rows, cols)), shape=(len(self), n))
        return T if sparse else T.toarray()

    # -- derived results ----------------------------------------------------------------
    def rules(self, min_confidence: float = 0.0, **kw) -> pd.DataFrame:
        """Sequential rules ``prefix ⇒ suffix`` (see :func:`spmviz.mining.sequential_rules`)."""
        from .mining.rules import sequential_rules

        return sequential_rules(self, min_confidence=min_confidence, **kw)

    def to_networkx(self, kind: str = "extension", **kw):
        """A networkx graph of the pattern set: ``"extension"``, ``"lattice"`` or ``"similarity"``."""
        from . import networks

        if kind == "extension":
            return networks.extension_network(self, **kw)
        if kind == "lattice":
            return networks.pattern_lattice(self, **kw)
        if kind == "similarity":
            return networks.similarity_graph(self, **kw)
        raise ValueError(f"unknown kind {kind!r}")

    def write(self, path, **kw) -> None:
        """Write the pattern set (format from the extension: .csv, .json, .txt (SPMF), .xlsx)."""
        from .io import write_patterns

        write_patterns(self, path, **kw)
