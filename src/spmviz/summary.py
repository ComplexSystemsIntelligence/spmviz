"""MDL summarisation: a small set of patterns that compresses the database.

The pattern explosion makes long lists of frequent sequences unreadable. The
Minimum Description Length principle selects instead the patterns that,
together, describe the data most succinctly (Krimp: Vreeken, van Leeuwen &
Siebes, 2011; SQS for sequences: Tatti & Vreeken, 2012). This module implements
a transparent variant: patterns cover *contiguous* runs of elements, every
sequence is covered greedily from left to right with the code table (longer
patterns first), codes are optimal Shannon codes of the usages, and candidates
are accepted one by one when they shorten the total description
:math:`L(\\mathcal{CT}) + L(\\mathcal{D}\\mid\\mathcal{CT})`.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .data import SequenceDatabase
from .patterns import PatternSet

__all__ = ["MDLSummary", "mdl_summary"]


@dataclass
class MDLSummary:
    """Result of :func:`mdl_summary`.

    Attributes
    ----------
    patterns : PatternSet
        Selected patterns (length at least 2), in code-table order.
    total_length, baseline_length : float
        Description length (bits) with the selected patterns and with singletons only.
    usage : dict
        Number of times each code (pattern tuple or singleton) is used in the cover.
    covers : list of list of (start, stop, code)
        Cover of every sequence; ``code`` is a pattern index (>= 0) or -1 for a singleton.
    history : pandas.DataFrame
        Accepted candidates with the description length after each acceptance.
    """

    patterns: PatternSet
    total_length: float
    baseline_length: float
    usage: dict
    covers: list
    history: pd.DataFrame = field(repr=False)

    @property
    def compression(self) -> float:
        """Relative description length, total / baseline (smaller is better)."""
        return self.total_length / self.baseline_length if self.baseline_length else 1.0

    def to_frame(self) -> pd.DataFrame:
        labels = self.patterns.labels()
        rows = [(labels[k], int(self.patterns.support[k]), self.usage.get(p, 0), len(p))
                for k, p in enumerate(self.patterns.patterns)]
        return pd.DataFrame(rows, columns=["pattern", "support", "usage", "size"])


def _encode(db: SequenceDatabase):
    toks: dict = {}
    seqs = []
    for s in db:
        row = []
        for e in s:
            if e not in toks:
                toks[e] = len(toks)
            row.append(toks[e])
        seqs.append(row)
    return seqs, toks


def _cover(seqs, table, by_first):
    usage: Counter = Counter()
    covers = []
    for s in seqs:
        i, cov = 0, []
        L = len(s)
        while i < L:
            hit = -1
            for k in by_first.get(s[i], ()):
                p = table[k]
                m = len(p)
                if i + m <= L and tuple(s[i:i + m]) == p:
                    hit = k
                    break
            if hit >= 0:
                usage[("P", hit)] += 1
                cov.append((i, i + len(table[hit]), hit))
                i += len(table[hit])
            else:
                usage[("S", s[i])] += 1
                cov.append((i, i + 1, -1))
                i += 1
        covers.append(cov)
    return usage, covers


def _length(usage, table, st_len):
    total = sum(usage.values())
    if total == 0:
        return 0.0
    data, model = 0.0, 0.0
    for key, u in usage.items():
        if u <= 0:
            continue
        code = -np.log2(u / total)
        data += u * code
        if key[0] == "P":
            model += code + sum(st_len[t] for t in table[key[1]])
        else:
            model += code + st_len[key[1]]
    return data + model


def mdl_summary(db: SequenceDatabase, ps: PatternSet | None = None, max_patterns: int = 30,
                min_support: float | int = 0.02, max_length: int = 8, prune: bool = True) -> MDLSummary:
    """Greedy MDL selection of contiguous patterns.

    Parameters
    ----------
    db : SequenceDatabase
    ps : PatternSet, optional
        Candidates; by default the contiguous patterns (``max_gap=1``) of ``db``
        with ``min_support`` and ``max_length``. Gapped candidates are ignored.
    max_patterns : int
        Stop after accepting this many patterns.
    prune : bool
        After the greedy pass, drop accepted patterns whose removal shortens the description.

    Returns
    -------
    MDLSummary
    """
    from .mining import mine

    seqs, toks = _encode(db)
    if ps is None:
        ps = mine(db, min_support, max_gap=1, max_length=max_length)
    freq = Counter(t for s in seqs for t in s)
    tot = sum(freq.values())
    st_len = {t: -np.log2(c / tot) for t, c in freq.items()}
    cand = []
    for k, p in enumerate(ps.patterns):
        if len(p) < 2 or any(e not in toks for e in p):
            continue
        cand.append((k, tuple(toks[e] for e in p)))
    sup = ps.support
    cand.sort(key=lambda c: (-(sup[c[0]] * (len(c[1]) - 1)), -len(c[1])))
    table: list = []
    origin: list = []

    def index(table):
        by_first = defaultdict(list)
        order = sorted(range(len(table)), key=lambda k: (-len(table[k]), k))
        for k in order:
            by_first[table[k][0]].append(k)
        return by_first

    usage, covers = _cover(seqs, table, index(table))
    base = _length(usage, table, st_len)
    best = base
    hist = []
    for k, p in cand:
        if len(table) >= max_patterns:
            break
        table.append(p)
        u, c = _cover(seqs, table, index(table))
        L = _length(u, table, st_len)
        if L < best:
            best = L
            origin.append(k)
            hist.append((ps.label(k), L))
        else:
            table.pop()
    if prune and table:
        changed = True
        while changed:
            changed = False
            for j in range(len(table) - 1, -1, -1):
                t2 = table[:j] + table[j + 1:]
                u, c = _cover(seqs, t2, index(t2))
                L = _length(u, t2, st_len)
                if L < best:
                    best, table = L, t2
                    origin = origin[:j] + origin[j + 1:]
                    changed = True
    usage, covers = _cover(seqs, table, index(table))
    used = [j for j in range(len(table)) if usage.get(("P", j), 0) > 0]
    if len(used) < len(table):  # drop patterns that the final cover never uses
        table = [table[j] for j in used]
        origin = [origin[j] for j in used]
        usage, covers = _cover(seqs, table, index(table))
    total = _length(usage, table, st_len)
    sel = ps.subset(origin)
    use = {sel.patterns[k]: usage.get(("P", k), 0) for k in range(len(sel))}
    return MDLSummary(sel, float(total), float(base), use, covers,
                      pd.DataFrame(hist, columns=["accepted", "description_length"]))

