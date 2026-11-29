"""Helpers shared by the built-in miners."""

from __future__ import annotations

import math

import numpy as np

from ..data import Constraints, SequenceDatabase
from ..patterns import PatternSet


def resolve_min_support(min_support: float | int, n: int) -> int:
    """Absolute minimum support.

    A float in (0, 1] is relative and rounded up (SPMF convention); an int is absolute.

    Examples
    --------
    >>> resolve_min_support(0.01, 1503), resolve_min_support(5, 100), resolve_min_support(1.0, 7)
    (16, 5, 7)
    """
    if isinstance(min_support, bool):
        raise TypeError("min_support must be a number")
    if isinstance(min_support, (float, np.floating)):
        if not 0 < min_support <= 1:
            raise ValueError("a relative min_support must lie in (0, 1]")
        return max(1, math.ceil(min_support * n - 1e-9))
    ms = int(min_support)
    if ms < 1:
        raise ValueError("an absolute min_support must be at least 1")
    return ms


def make_constraints(min_gap=None, max_gap=None, max_span=None, gap_unit="index") -> Constraints:
    return Constraints(min_gap=min_gap, max_gap=max_gap, max_span=max_span, gap_unit=gap_unit)


def build_patternset(
    results: list,
    db: SequenceDatabase,
    params: dict,
    min_length: int = 1,
) -> PatternSet:
    """Decode ``(pattern_codes, sids)`` pairs into a :class:`PatternSet` in canonical order.

    The canonical order is by length, then by the item codes, so that every
    algorithm returns the same table for the same input.
    """
    items = db._encoded().items
    rows = []
    for pat, sids in results:
        length = sum(len(e) for e in pat)
        if length < min_length:
            continue
        key = (length, tuple(c for e in pat for c in (*e, -1)))
        rows.append((key, pat, sids))
    rows.sort(key=lambda r: r[0])
    patterns = [tuple(tuple(items[c] for c in e) for e in pat) for _, pat, _ in rows]
    sids = [np.asarray(s, dtype=int) for _, _, s in rows]
    support = [len(s) for s in sids]
    return PatternSet(patterns, support, sids, len(db), db, params)
