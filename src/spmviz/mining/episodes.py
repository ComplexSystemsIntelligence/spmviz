"""Frequent episodes in one long event sequence (WINEPI and MINEPI).

Mannila, H., Toivonen, H., Verkamo, A. I. (1997). Discovery of frequent episodes
in event sequences. Data Mining and Knowledge Discovery 1(3), 259–289.

Alarm and event logs are often one long stream without case identifiers.
*Serial* episodes are ordered (:math:`a` then :math:`b`), *parallel* episodes
are sets of events occurring together within a window of width :math:`w`.

The implementation needs no materialized windows. The window
:math:`[s, s+w)` contains an occurrence :math:`[t_s, t_e]` iff
:math:`s\\in(t_e-w, t_s]`; the WINEPI frequency of a serial episode is
therefore the measure of the union of these intervals over its minimal
occurrences, divided by the length :math:`T+w` of the range of window starts.
Parallel episodes intersect, item by item, the unions of the intervals
:math:`(t-w, t]` of their occurrences.
"""

from __future__ import annotations

from collections import defaultdict
from itertools import combinations

import numpy as np

from ..data import SequenceDatabase, _norm_itemset, _py, item_key
from ..patterns import PatternSet

__all__ = ["EpisodeSet", "mine_episodes"]


class EpisodeSet(PatternSet):
    """Frequent episodes with WINEPI frequencies and minimal occurrences.

    Attributes
    ----------
    frequency : numpy.ndarray
        WINEPI frequency: fraction of the windows of width ``window`` that contain the episode.
    occurrences : list of numpy.ndarray
        Minimal occurrences ``(t_start, t_end)`` of every serial episode (empty for parallel ones).
    window : float
    kind : {"serial", "parallel"}
    """

    frequency: np.ndarray
    occurrences: list
    window: float
    kind: str

    def subset(self, idx):
        idx = [int(i) for i in idx]
        out = EpisodeSet([self._patterns[i] for i in idx], self._support[idx], None, self.n_sequences, self.db, self.params)
        out.frequency = self.frequency[idx]
        out.occurrences = [self.occurrences[i] for i in idx]
        out.window, out.kind = self.window, self.kind
        return out

    @property
    def sids(self):  # episodes live in one sequence
        return [np.array([0]) for _ in self._patterns]

    def to_frame(self, style: str = "arrow"):
        df = super().to_frame(style)
        df.insert(2, "frequency", self.frequency)
        df = df.rename(columns={"support": "minimal_occurrences"})
        return df.drop(columns=["rel_support"])


def _stream(data, times) -> tuple[np.ndarray, list]:
    """Events as (sorted times, items)."""
    if isinstance(data, SequenceDatabase):
        if len(data) == 1:
            seq = data[0]
            ts = data.times[0] if data.times is not None else np.arange(len(seq), dtype=float)
            ev = [(float(t), it) for t, e in zip(ts, seq, strict=True) for it in e]
        else:
            raise ValueError("pass a single long sequence (or a database with one sequence)")
    else:
        seq = [_norm_itemset(e) for e in data]
        ts = np.arange(len(seq), dtype=float) if times is None else np.asarray(times, dtype=float)
        if len(ts) != len(seq):
            raise ValueError("one timestamp per event is needed")
        ev = [(float(t), it) for t, e in zip(ts, seq, strict=True) for it in e]
    ev.sort(key=lambda x: x[0])
    return np.array([t for t, _ in ev]), [_py(i) for _, i in ev]


def _union_measure(a: np.ndarray, b: np.ndarray) -> float:
    """Measure of the union of the half-open intervals (a_i, b_i]."""
    if len(a) == 0:
        return 0.0
    order = np.argsort(a, kind="stable")
    a, b = a[order], b[order]
    total, cur_a, cur_b = 0.0, a[0], b[0]
    for x, y in zip(a[1:], b[1:], strict=True):
        if x <= cur_b:
            cur_b = max(cur_b, y)
        else:
            total += cur_b - cur_a
            cur_a, cur_b = x, y
    return total + (cur_b - cur_a)


def _merge(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Disjoint sorted intervals (rows (lo, hi]) of the union of (a_i, b_i]."""
    order = np.argsort(a, kind="stable")
    out = []
    for x, y in zip(a[order], b[order], strict=True):
        if out and x <= out[-1][1]:
            out[-1][1] = max(out[-1][1], y)
        else:
            out.append([x, y])
    return np.array(out, dtype=float).reshape(-1, 2)


def _intersect(P: np.ndarray, Q: np.ndarray) -> np.ndarray:
    i = j = 0
    out = []
    while i < len(P) and j < len(Q):
        lo, hi = max(P[i, 0], Q[j, 0]), min(P[i, 1], Q[j, 1])
        if lo < hi:
            out.append((lo, hi))
        if P[i, 1] < Q[j, 1]:
            i += 1
        else:
            j += 1
    return np.array(out, dtype=float).reshape(-1, 2)


def mine_episodes(
    data,
    window: float,
    min_frequency: float | None = None,
    min_count: int | None = None,
    kind: str = "serial",
    times=None,
    max_length: int | None = None,
) -> EpisodeSet:
    """Frequent serial or parallel episodes of one event stream.

    Parameters
    ----------
    data : sequence of items or SequenceDatabase with one sequence
        The event stream; elements may be itemsets (simultaneous events).
    window : float
        Window width :math:`w` (time units of ``times``; event index units by default).
    min_frequency : float, optional
        WINEPI threshold on the fraction of windows containing the episode.
    min_count : int, optional
        MINEPI threshold on the number of minimal occurrences of width below ``window``
        (serial episodes only). Give one of the two thresholds.
    kind : {"serial", "parallel"}
    times : array-like, optional
        Timestamps of the elements of ``data``.
    max_length : int, optional

    Returns
    -------
    EpisodeSet

    Examples
    --------
    >>> ep = mine_episodes(list("abcabcabd"), window=3, min_frequency=0.2)
    >>> round(float(ep.frequency[ep.index_of("a b")]), 3)
    0.545
    """
    if (min_frequency is None) == (min_count is None):
        raise ValueError("give exactly one of min_frequency (WINEPI) and min_count (MINEPI)")
    if kind not in ("serial", "parallel"):
        raise ValueError("kind must be 'serial' or 'parallel'")
    if kind == "parallel" and min_count is not None:
        raise ValueError("MINEPI counts are implemented for serial episodes")
    t, items = _stream(data, times)
    if len(t) == 0:
        raise ValueError("the stream is empty")
    w = float(window)
    span = float(t[-1] - t[0]) + w
    maxlen = max_length or 10**9
    occ: dict = defaultdict(list)
    for ti, it in zip(t, items, strict=True):
        occ[it].append(ti)
    occ = {k: np.asarray(v) for k, v in occ.items()}
    alphabet = sorted(occ, key=item_key)
    pats, sups, freqs, occs = [], [], [], []

    if kind == "serial":
        def freq_of(ts, te):
            return _union_measure(te - w, ts) / span

        def ok(ts, te):
            return (len(ts) >= min_count) if min_count is not None else (freq_of(ts, te) >= min_frequency)

        frontier = []
        for it in alphabet:
            ts = te = occ[it]
            if ok(ts, te):
                frontier.append((((it,),), ts, te))
        freq_items = [p[0][0] for p, _, _ in frontier]
        while frontier:
            pat, ts, te = frontier.pop()
            pats.append(pat)
            sups.append(len(ts))
            freqs.append(freq_of(ts, te))
            occs.append(np.column_stack([ts, te]))
            if len(pat) >= maxlen:
                continue
            for b in freq_items:
                ob = occ[b]
                k = np.searchsorted(ob, te, side="right")
                has = k < len(ob)
                if not has.any():
                    continue
                ts2, tb = ts[has], ob[k[has]]
                keep = (tb - ts2) < w
                ts2, tb = ts2[keep], tb[keep]
                if len(ts2) == 0:
                    continue
                # minimal occurrences: for equal ends keep the latest start
                last = np.r_[tb[1:] != tb[:-1], True]
                ts2, tb = ts2[last], tb[last]
                if ok(ts2, tb):
                    frontier.append((pat + ((b,),), ts2, tb))
    else:
        U = {it: _merge(occ[it] - w, occ[it]) for it in alphabet}

        def meas(I):
            return float((I[:, 1] - I[:, 0]).sum()) if len(I) else 0.0

        level = {}
        for it in alphabet:
            f = meas(U[it]) / span
            if f >= min_frequency:
                level[(it,)] = U[it]
        k = 1
        while level:
            for s, I in level.items():
                pats.append((s,))
                f = meas(I) / span
                freqs.append(f)
                sups.append(int(round(meas(I))))
                occs.append(np.empty((0, 2)))
            if k >= maxlen:
                break
            keys = sorted(level, key=lambda s: [item_key(i) for i in s])
            new = {}
            for a, b in combinations(keys, 2):
                if a[:-1] != b[:-1]:
                    continue
                c = tuple(sorted(set(a) | set(b), key=item_key))
                if any(tuple(x for x in c if x != y) not in level for y in c):
                    continue
                I = _intersect(level[a], U[b[-1]])
                if meas(I) / span >= min_frequency:
                    new[c] = I
            level = new
            k += 1

    order = sorted(range(len(pats)), key=lambda i: (sum(len(e) for e in pats[i]),
                                                   [item_key(x) for e in pats[i] for x in e]))
    db = SequenceDatabase([[_norm_itemset(i) for i in items]], times=[t])
    out = EpisodeSet([pats[i] for i in order], [sups[i] for i in order], None, None, db,
                     {"algorithm": f"episodes-{kind}", "window": w, "min_frequency": min_frequency,
                      "min_count": min_count, "max_length": max_length,
                      "constraints": {"min_gap": None, "max_gap": None, "max_span": None, "gap_unit": "index"}})
    out.frequency = np.array([freqs[i] for i in order], dtype=float)
    out.occurrences = [occs[i] for i in order]
    out.window, out.kind = w, kind
    return out
