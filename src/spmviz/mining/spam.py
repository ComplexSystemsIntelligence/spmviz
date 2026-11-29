"""SPAM and CM-SPAM: depth-first mining on vertical bitmaps.

Ayres, J., Flannick, J., Gehrke, J., Yiu, T. (2002). Sequential pattern mining
using a bitmap representation. Proc. ACM SIGKDD, 429–435.

Fournier-Viger, P., Gomariz, A., Campos, M., Thomas, R. (2014). Fast vertical
mining of sequential patterns using co-occurrence information. PAKDD 2014,
LNCS 8443, 40–52. (CM-SPAM, the algorithm used by Bántay & Abonyi, 2024.)

The bitmap of a pattern has one bit per element of the database (sequences laid
out one after the other); a bit is set where an occurrence of the pattern ends.
Python integers serve as arbitrary-length bit vectors, so the s-step (shift
within sequences), the i-step (AND) and the support count (popcount of the
last bit of every non-empty sequence segment) are a handful of big-integer
operations. Gap constraints are exact: the s-step with ``max_gap`` ORs the
bitmap shifted by ``min_gap..max_gap`` positions.
"""

from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np

from ..data import SequenceDatabase
from ..patterns import PatternSet
from ._common import build_patternset, make_constraints, resolve_min_support

__all__ = ["cmspam", "spam"]


def _int_from_bits(bits: np.ndarray) -> int:
    return int.from_bytes(np.packbits(bits.astype(np.uint8), bitorder="little").tobytes(), "little")


def _bit_positions(x: int) -> np.ndarray:
    if x == 0:
        return np.array([], dtype=int)
    b = x.to_bytes((x.bit_length() + 7) // 8, "little")
    return np.flatnonzero(np.unpackbits(np.frombuffer(b, dtype=np.uint8), bitorder="little"))


class _Bitmaps:
    def __init__(self, enc_seqs: list, items: list[int]):
        lengths = np.array([len(s) for s in enc_seqs], dtype=int)
        self.offsets = np.concatenate([[0], np.cumsum(lengths)])
        self.total = int(self.offsets[-1])
        self.maxlen = int(lengths.max()) if len(lengths) else 0
        self.idx = np.concatenate([np.arange(L) for L in lengths]) if self.total else np.array([], int)
        last = np.zeros(self.total, dtype=bool)
        nz = lengths > 0
        last[(self.offsets[1:] - 1)[nz]] = True
        self.LAST = _int_from_bits(last)
        self.last_pos = self.offsets[1:] - 1
        self._masks: dict[int, int] = {}
        bits = {it: np.zeros(self.total, dtype=bool) for it in items}
        for sid, s in enumerate(enc_seqs):
            off = self.offsets[sid]
            for j, e in enumerate(s):
                for it in e:
                    if it in bits:
                        bits[it][off + j] = True
        self.item = {it: _int_from_bits(b) for it, b in bits.items()}

    def mask(self, d: int) -> int:
        """Bits at positions whose index within their sequence is at least ``d``."""
        m = self._masks.get(d)
        if m is None:
            m = _int_from_bits(self.idx >= d)
            self._masks[d] = m
        return m

    def fill(self, B: int) -> int:
        """Set every bit at and after the first set bit of each sequence segment."""
        Y, d = B, 1
        while d < self.maxlen:
            Y |= (Y << d) & self.mask(d)
            d <<= 1
        return Y

    def s_step(self, B: int, lo: int, hi: int | None) -> int:
        if hi is None:
            return (self.fill(B) << lo) & self.mask(lo)
        R = 0
        for d in range(lo, min(hi, self.maxlen) + 1):
            R |= (B << d) & self.mask(d)
        return R

    def support(self, B: int) -> int:
        return (self.fill(B) & self.LAST).bit_count()

    def sids(self, B: int) -> np.ndarray:
        pos = _bit_positions(self.fill(B) & self.LAST)
        return np.searchsorted(self.last_pos, pos)


def _cmaps(enc: list, freq: set, minsup: int, lo: int, hi: int | None):
    cs: Counter = Counter()
    ci: Counter = Counter()
    for s in enc:
        pairs_s, pairs_i = set(), set()
        L = len(s)
        for e in s:
            fe = [i for i in e if i in freq]
            for a_ix in range(len(fe)):
                for b in fe[a_ix + 1:]:
                    pairs_i.add((fe[a_ix], b))
        if hi is None:
            suffix: list[set] = [set()] * (L + 1)
            acc: set = set()
            for j in range(L - 1, -1, -1):
                acc = acc | {i for i in s[j] if i in freq}
                suffix[j] = acc
            seen = set()
            for j, e in enumerate(s):
                nxt = suffix[j + lo] if j + lo <= L else set()
                for a in e:
                    if a in freq and a not in seen:
                        seen.add(a)
                        for b in nxt:
                            pairs_s.add((a, b))
        else:
            for j, e in enumerate(s):
                fa = [i for i in e if i in freq]
                if not fa:
                    continue
                for d in range(lo, hi + 1):
                    if j + d >= L:
                        break
                    for b in s[j + d]:
                        if b in freq:
                            for a in fa:
                                pairs_s.add((a, b))
        cs.update(pairs_s)
        ci.update(pairs_i)
    cmap_s: dict = defaultdict(set)
    cmap_i: dict = defaultdict(set)
    for (a, b), c in cs.items():
        if c >= minsup:
            cmap_s[a].add(b)
    for (a, b), c in ci.items():
        if c >= minsup:
            cmap_i[a].add(b)
    return cmap_s, cmap_i


def _mine(db, min_support, max_length, min_length, min_gap, max_gap, use_cmap, name) -> PatternSet:
    con = make_constraints(min_gap, max_gap, None, "index")
    n = len(db)
    minsup = resolve_min_support(min_support, n) if n else 1
    maxlen = max_length if max_length is not None else 10**9
    enc = db._encoded().seqs
    counts = Counter(it for s in enc for it in {i for e in s for i in e})
    freq = sorted(it for it, c in counts.items() if c >= minsup)
    bm = _Bitmaps(enc, freq)
    lo, hi = int(con.lo), (None if con.max_gap is None else int(con.max_gap))
    if lo < 1:
        raise ValueError("min_gap must be at least 1 for the bitmap miners")
    cmap_s, cmap_i = _cmaps(enc, set(freq), minsup, lo, hi) if use_cmap else (None, None)
    results = []
    # explicit stack: (pattern, bitmap, s-candidates, i-candidates)
    stack = []
    for it in freq:
        B = bm.item[it]
        results.append((((it,),), bm.sids(B)))
        stack.append((((it,),), B, freq, [j for j in freq if j > it]))
    while stack:
        pat, B, s_cands, i_cands = stack.pop()
        if sum(len(e) for e in pat) >= maxlen:
            continue
        last_set = pat[-1]
        S = bm.s_step(B, lo, hi)
        fs, fi = [], []
        if S:
            for it in s_cands:
                if use_cmap and any(it not in cmap_s[a] for a in last_set):
                    continue
                C = S & bm.item[it]
                if C.bit_count() >= minsup and bm.support(C) >= minsup:
                    fs.append((it, C))
        for it in i_cands:
            if use_cmap and any(it not in cmap_i[a] for a in last_set):
                continue
            C = B & bm.item[it]
            if C.bit_count() >= minsup and bm.support(C) >= minsup:
                fi.append((it, C))
        s_list = [it for it, _ in fs]
        i_list = [it for it, _ in fi]
        # With a maximum gap, P.x.y frequent does not imply P.y frequent (dropping x
        # widens the gap), so the s-candidates of an s-extension are not inherited.
        s_next = freq if hi is not None else s_list
        for it, C in fs:
            child = pat + ((it,),)
            results.append((child, bm.sids(C)))
            stack.append((child, C, s_next, [j for j in s_list if j > it]))
        for it, C in fi:
            child = pat[:-1] + (last_set + (it,),)
            results.append((child, bm.sids(C)))
            stack.append((child, C, s_list, [j for j in i_list if j > it]))
    params = {
        "algorithm": name,
        "min_support": min_support,
        "min_support_abs": minsup,
        "max_length": max_length,
        "min_length": min_length,
        "constraints": con.as_dict(),
    }
    return build_patternset(results, db, params, min_length)


def cmspam(
    db: SequenceDatabase,
    min_support: float | int = 0.1,
    max_length: int | None = None,
    min_length: int = 1,
    min_gap: int | None = None,
    max_gap: int | None = None,
) -> PatternSet:
    """Mine frequent sequential patterns with CM-SPAM (bitmaps + co-occurrence pruning).

    Parameters
    ----------
    db : SequenceDatabase
    min_support : float or int
    max_length, min_length : int
    min_gap, max_gap : int, optional
        Gap constraints in index units (``max_gap=1``: adjacent elements).

    Examples
    --------
    >>> import spmviz as sv
    >>> db = sv.SequenceDatabase(["abcb", "abbc", "bca"])
    >>> cmspam(db, 2).support_of("b c")
    3
    >>> cmspam(db, 2, max_gap=1).support_of("a c")
    Traceback (most recent call last):
    ...
    KeyError: (('a',), ('c',))
    """
    return _mine(db, min_support, max_length, min_length, min_gap, max_gap, True, "cmspam")


def spam(
    db: SequenceDatabase,
    min_support: float | int = 0.1,
    max_length: int | None = None,
    min_length: int = 1,
    min_gap: int | None = None,
    max_gap: int | None = None,
) -> PatternSet:
    """Mine frequent sequential patterns with SPAM (bitmaps, Apriori candidate pruning only)."""
    return _mine(db, min_support, max_length, min_length, min_gap, max_gap, False, "spam")
