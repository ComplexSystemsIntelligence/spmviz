"""SPADE: sequential pattern discovery using equivalence classes.

Zaki, M. J. (2001). SPADE: An efficient algorithm for mining frequent
sequences. Machine Learning 42(1–2), 31–60.

Each pattern carries a vertical id-list ``{sid: sorted end positions}``.
Patterns sharing a prefix form an equivalence class; temporal joins of two
atoms of a class give the patterns of the next level (depth-first). No gap
constraints (use PrefixSpan, CM-SPAM or GSP for constrained mining).
"""

from __future__ import annotations

from collections import defaultdict

from ..data import SequenceDatabase
from ..patterns import PatternSet
from ._common import build_patternset, resolve_min_support

__all__ = ["spade"]


def _temporal(x: dict, y: dict) -> dict:
    out = {}
    for sid, xs in x.items():
        ys = y.get(sid)
        if ys:
            m = xs[0]
            r = [e for e in ys if e > m]
            if r:
                out[sid] = r
    return out


def _equality(x: dict, y: dict) -> dict:
    out = {}
    for sid, xs in x.items():
        ys = y.get(sid)
        if ys:
            r = sorted(set(xs).intersection(ys))
            if r:
                out[sid] = r
    return out


def spade(
    db: SequenceDatabase,
    min_support: float | int = 0.1,
    max_length: int | None = None,
    min_length: int = 1,
) -> PatternSet:
    """Mine frequent sequential patterns with SPADE (vertical id-lists).

    Examples
    --------
    >>> import spmviz as sv
    >>> db = sv.SequenceDatabase([["a", ("b", "c")], ["a", "b", "c"], [("b", "c"), "a"]])
    >>> spade(db, 2).support_of("(b c)")
    2
    """
    n = len(db)
    minsup = resolve_min_support(min_support, n) if n else 1
    maxlen = max_length if max_length is not None else 10**9
    enc = db._encoded().seqs
    idl: dict = defaultdict(dict)
    for sid, s in enumerate(enc):
        for q, e in enumerate(s):
            for it in e:
                idl[it].setdefault(sid, []).append(q)
    atoms = sorted((it, "s", lst) for it, lst in idl.items() if len(lst) >= minsup)
    results = []
    # stack of classes: (prefix pattern, atoms) where an atom is (item, kind, idlist)
    for it, _, lst in atoms:
        results.append((((it,),), sorted(lst)))
    stack = [((), atoms)]
    while stack:
        prefix, cls = stack.pop()
        for x_it, x_kind, x_l in cls:
            px = prefix + ((x_it,),) if x_kind == "s" else prefix[:-1] + (prefix[-1] + (x_it,),)
            if sum(len(e) for e in px) >= maxlen:
                continue
            new = []
            for y_it, y_kind, y_l in cls:
                if x_kind == "i" and y_kind == "i":
                    if y_it > x_it:
                        j = _equality(x_l, y_l)
                        if len(j) >= minsup:
                            new.append((y_it, "i", j))
                elif x_kind == "i" and y_kind == "s":
                    j = _temporal(x_l, y_l)
                    if len(j) >= minsup:
                        new.append((y_it, "s", j))
                elif x_kind == "s" and y_kind == "s":
                    j = _temporal(x_l, y_l)
                    if len(j) >= minsup:
                        new.append((y_it, "s", j))
                    if y_it > x_it:
                        j = _equality(x_l, y_l)
                        if len(j) >= minsup:
                            new.append((y_it, "i", j))
            for y_it, y_kind, y_l in new:
                child = px + ((y_it,),) if y_kind == "s" else px[:-1] + (px[-1] + (y_it,),)
                results.append((child, sorted(y_l)))
            if new:
                stack.append((px, sorted(new, key=lambda a: (a[0], a[1]))))
    params = {"algorithm": "spade", "min_support": min_support, "min_support_abs": minsup,
              "max_length": max_length, "min_length": min_length,
              "constraints": {"min_gap": None, "max_gap": None, "max_span": None, "gap_unit": "index"}}
    return build_patternset(results, db, params, min_length)
