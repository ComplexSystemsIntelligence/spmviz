"""PrefixSpan: sequential pattern mining by prefix-projected pattern growth.

Pei, J., Han, J., Mortazavi-Asl, B., Wang, J., Pinto, H., Chen, Q., Dayal, U.,
Hsu, M.-C. (2004). Mining sequential patterns by pattern-growth: the PrefixSpan
approach. IEEE Transactions on Knowledge and Data Engineering 16(11), 1424–1440.

Two code paths are used. For databases with one item per element and without
gap or span constraints the classic pseudo-projection (sequence id, start
position) is used. Otherwise the projection keeps, for every supporting
sequence, all end positions of the occurrences of the prefix together with the
latest possible start, which makes gap, span and time constraints exact.
"""

from __future__ import annotations

import heapq
from bisect import bisect_left
from collections import Counter, defaultdict

from ..data import Constraints, SequenceDatabase
from ..patterns import PatternSet
from ._common import build_patternset, make_constraints, resolve_min_support

__all__ = ["prefixspan"]


class _TopK:
    """Keeps the k best supports and the dynamic threshold (TKS-style)."""

    def __init__(self, k: int, floor: int):
        self.k, self.floor, self.heap = k, floor, []

    @property
    def minsup(self) -> int:
        if len(self.heap) < self.k:
            return self.floor
        return max(self.floor, self.heap[0])

    def push(self, s: int) -> None:
        heapq.heappush(self.heap, s)
        if len(self.heap) > self.k:
            heapq.heappop(self.heap)


def prefixspan(
    db: SequenceDatabase,
    min_support: float | int = 0.1,
    max_length: int | None = None,
    min_length: int = 1,
    min_gap: float | None = None,
    max_gap: float | None = None,
    max_span: float | None = None,
    gap_unit: str = "index",
    top_k: int | None = None,
) -> PatternSet:
    """Mine frequent sequential patterns with PrefixSpan.

    Parameters
    ----------
    db : SequenceDatabase
    min_support : float or int
        Relative (float in (0, 1]) or absolute (int) minimum support.
    max_length, min_length : int
        Bounds on the number of items of the reported patterns.
    min_gap, max_gap, max_span, gap_unit
        Occurrence constraints (see :class:`spmviz.Constraints`).
    top_k : int, optional
        Return the ``top_k`` most frequent patterns instead (``min_support`` is
        then a floor); ties at the k-th support are all kept.

    Returns
    -------
    PatternSet

    Examples
    --------
    >>> import spmviz as sv
    >>> db = sv.SequenceDatabase(["abcb", "abbc", "bca"])
    >>> ps = prefixspan(db, min_support=2)
    >>> ps.support_of("a b c")
    2
    """
    con = make_constraints(min_gap, max_gap, max_span, gap_unit)
    if con.gap_unit == "time" and not db.has_times:
        raise ValueError("gap_unit='time' needs a database with timestamps")
    n = len(db)
    minsup = resolve_min_support(min_support, n) if n else 1
    maxlen = max_length if max_length is not None else 10**9
    tk = _TopK(top_k, minsup) if top_k else None
    if db.is_simple and con.unconstrained:
        results = _simple(db, minsup, maxlen, tk)
    else:
        results = _general(db, minsup, maxlen, con, tk)
    if tk is not None:
        thr = tk.minsup
        results = [(p, s) for p, s in results if len(s) >= thr]
        minsup = thr
    params = {
        "algorithm": "prefixspan",
        "min_support": min_support,
        "min_support_abs": minsup,
        "max_length": max_length,
        "min_length": min_length,
        "constraints": con.as_dict(),
        "top_k": top_k,
    }
    return build_patternset(results, db, params, min_length)


def _simple(db: SequenceDatabase, minsup: int, maxlen: int, tk: _TopK | None) -> list:
    seqs = [[e[0] for e in s] for s in db._encoded().seqs]
    positions = []
    for s in seqs:
        d = defaultdict(list)
        for j, it in enumerate(s):
            d[it].append(j)
        positions.append(d)
    results = []
    stack = [((), [(sid, 0) for sid in range(len(seqs))])]
    while stack:
        prefix, proj = stack.pop()
        thr = tk.minsup if tk else minsup
        counts: Counter = Counter()
        for sid, st in proj:
            counts.update(set(seqs[sid][st:]))
        children = []
        for item, c in counts.items():
            if c < thr:
                continue
            newproj = []
            for sid, st in proj:
                lst = positions[sid].get(item)
                if not lst:
                    continue
                k = bisect_left(lst, st)
                if k < len(lst):
                    newproj.append((sid, lst[k] + 1))
            pat = prefix + ((item,),)
            results.append((pat, [sid for sid, _ in newproj]))
            if tk:
                tk.push(len(newproj))
            children.append((len(newproj), pat, newproj))
        if len(prefix) + 1 < maxlen:
            children.sort(key=lambda c: c[0])  # most frequent explored first (top-k)
            for _, pat, newproj in children:
                stack.append((pat, newproj))
    return results


def _general(db: SequenceDatabase, minsup: int, maxlen: int, con: Constraints, tk: _TopK | None) -> list:
    enc = db._encoded().seqs
    times = db.times
    lo, hi, span = con.lo, con.max_gap, con.max_span
    timed = con.gap_unit == "time"
    plain = con.unconstrained

    def item_proj():
        proj: dict = defaultdict(dict)
        for sid, s in enumerate(enc):
            for q, e in enumerate(s):
                for it in e:
                    proj[it].setdefault(sid, {})[q] = q
        return proj

    results = []
    root = item_proj()
    stack = []
    for it, pr in root.items():
        if len(pr) >= (tk.minsup if tk else minsup):
            pat = ((it,),)
            results.append((pat, sorted(pr)))
            if tk:
                tk.push(len(pr))
            stack.append((pat, pr))
    stack.sort(key=lambda x: len(x[1]))
    while stack:
        pat, proj = stack.pop()
        thr = tk.minsup if tk else minsup
        if len(proj) < thr or sum(len(e) for e in pat) >= maxlen:
            continue
        last = pat[-1][-1]
        ext_i: dict = defaultdict(dict)
        ext_s: dict = defaultdict(dict)
        for sid, ends in proj.items():
            s = enc[sid]
            L = len(s)
            for q, st in ends.items():
                for it in s[q]:
                    if it > last:
                        d = ext_i[it].setdefault(sid, {})
                        if d.get(q, -1) < st:
                            d[q] = st
            if plain:
                q0 = min(ends)
                st0 = ends[q0]
                for q2 in range(q0 + 1, L):
                    for it in s[q2]:
                        d = ext_s[it].setdefault(sid, {})
                        if q2 not in d:
                            d[q2] = st0
                continue
            t = times[sid] if timed else None
            for q in sorted(ends):
                st = ends[q]
                for q2 in range(q + 1, L):
                    d_ = (t[q2] - t[q]) if timed else (q2 - q)
                    if hi is not None and d_ > hi:
                        break
                    if d_ < lo:
                        continue
                    if span is not None and ((t[q2] - t[st]) if timed else (q2 - st)) > span:
                        break
                    for it in s[q2]:
                        d = ext_s[it].setdefault(sid, {})
                        if d.get(q2, -1) < st:
                            d[q2] = st
        children = []
        for it, pr in ext_s.items():
            if len(pr) >= thr:
                children.append((len(pr), pat + ((it,),), pr))
        for it, pr in ext_i.items():
            if len(pr) >= thr:
                children.append((len(pr), pat[:-1] + (pat[-1] + (it,),), pr))
        children.sort(key=lambda c: c[0])
        for sup, child, pr in children:
            results.append((child, sorted(pr)))
            if tk:
                tk.push(sup)
            stack.append((child, pr))
    return results

