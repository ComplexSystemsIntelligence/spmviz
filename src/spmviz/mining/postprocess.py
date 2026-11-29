"""Closed, maximal and generator patterns by post-processing a pattern set.

A pattern is *closed* if no super-pattern has the same support, *maximal* if
no super-pattern is frequent, and a *generator* if no sub-pattern has the same
support (Yan, Han & Afshar, 2003, CloSpan; Wang & Han, 2004, BIDE; Fournier-Viger
et al., 2014, VMSP; Lo, Khoo & Li, 2008, generators). Patterns with the same
support and a containment relation have identical supporting sequence sets, so
closedness and generators are decided inside groups of equal ``sids``.
Containment is plain subsequence containment of the patterns.
"""

from __future__ import annotations

from collections import defaultdict

import numpy as np

from ..data import is_subpattern, pattern_items, pattern_length

__all__ = ["closed_mask", "generator_mask", "maximal_mask"]


def _groups(ps) -> dict:
    g = defaultdict(list)
    for k, s in enumerate(ps.sids):
        g[tuple(s.tolist())].append(k)
    return g


def closed_mask(ps) -> np.ndarray:
    """Boolean mask of the closed patterns of a pattern set."""
    pats, L = ps.patterns, ps.lengths
    keep = np.ones(len(pats), dtype=bool)
    for members in _groups(ps).values():
        if len(members) == 1:
            continue
        for a in members:
            for b in members:
                if L[b] > L[a] and is_subpattern(pats[a], pats[b]):
                    keep[a] = False
                    break
    return keep


def generator_mask(ps) -> np.ndarray:
    """Boolean mask of the generator patterns of a pattern set."""
    pats, L = ps.patterns, ps.lengths
    keep = np.ones(len(pats), dtype=bool)
    for members in _groups(ps).values():
        if len(members) == 1:
            continue
        for a in members:
            for b in members:
                if L[b] < L[a] and is_subpattern(pats[b], pats[a]):
                    keep[a] = False
                    break
    return keep


def maximal_mask(ps) -> np.ndarray:
    """Boolean mask of the maximal patterns of a pattern set."""
    pats = ps.patterns
    L = np.array([pattern_length(p) for p in pats])
    holders = defaultdict(set)
    for k, p in enumerate(pats):
        for it in set(pattern_items(p)):
            holders[it].add(k)
    keep = np.ones(len(pats), dtype=bool)
    for a, p in enumerate(pats):
        items = set(pattern_items(p))
        cand = set.intersection(*(holders[it] for it in items)) if items else set()
        for b in cand:
            if L[b] > L[a] and is_subpattern(p, pats[b]):
                keep[a] = False
                break
    return keep
