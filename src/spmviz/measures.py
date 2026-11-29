"""Pattern measures, continuation distributions, contrasts and similarities.

Interestingness measures of sequential patterns follow the survey of
Fournier-Viger et al. (2017) and the leverage of Petitjean et al. (2016); the
continuation distribution :math:`P(e\\mid\\varphi)` is the empirical
distribution of the element that follows the earliest occurrence of a pattern,
the basis of next-event prediction (Bántay et al., 2023) and of higher-order
networks (Xu, Wickramarathne & Chawla, 2016).
"""

from __future__ import annotations

from collections import Counter

import numpy as np
import pandas as pd

from .data import Constraints, SequenceDatabase, find_occurrence
from .patterns import PatternSet

__all__ = [
    "END",
    "content_similarity",
    "continuation",
    "continuation_entropy",
    "continuation_table",
    "contrast",
    "entropy",
    "pattern_counts",
    "pattern_measures",
    "time_statistics",
    "transaction_similarity",
]

END = "$"  # marks the end of a sequence in continuation distributions


def entropy(p) -> float:
    """Shannon entropy (bits) of a probability vector or a pandas Series."""
    p = np.asarray(p, dtype=float)
    p = p[p > 0]
    if p.sum() <= 0:
        return 0.0
    p = p / p.sum()
    return float(-(p * np.log2(p)).sum())


# ---------------------------------------------------------------------------
# continuation distributions
# ---------------------------------------------------------------------------
def continuation(
    db: SequenceDatabase,
    pattern,
    constraints: Constraints | None = None,
    include_end: bool = True,
    occurrence: str = "first",
    normalize: bool = True,
) -> pd.Series:
    """Distribution of the element that follows an occurrence of a pattern.

    Parameters
    ----------
    db : SequenceDatabase
    pattern : pattern
    constraints : Constraints, optional
        Constraints of the occurrence (e.g. ``Constraints(max_gap=1)`` for contiguous patterns).
    include_end : bool
        Count the end of the sequence as the outcome :data:`END` (``"$"``).
    occurrence : {"first", "all"}
        Use the earliest-ending occurrence per sequence or every occurrence end.
    normalize : bool
        Return probabilities instead of counts.

    Returns
    -------
    pandas.Series
        Indexed by item (and ``"$"``), sorted decreasingly. Items of a next element
        with several items share its unit weight.

    Examples
    --------
    >>> db = SequenceDatabase(["abc", "abd", "ab", "acd"])
    >>> continuation(db, "a b").to_dict()
    {'c': 0.3333333333333333, 'd': 0.3333333333333333, '$': 0.3333333333333333}
    """
    pat = db.pattern(pattern)
    con = constraints or Constraints()
    c: Counter = Counter()
    for k, s in enumerate(db):
        t = None if db.times is None else db.times[k]
        occ = find_occurrence(s, pat, con, t)
        if occ is None:
            continue
        ends = [occ[-1]]
        if occurrence == "all":
            ends, start = [], 0
            while True:
                o = find_occurrence(s, pat, con, t, start=start)
                if o is None:
                    break
                ends.append(o[-1])
                start = o[0] + 1
            ends = sorted(set(ends))
        for e in ends:
            if e + 1 < len(s):
                nxt = s[e + 1]
                for it in nxt:
                    c[it] += 1.0 / len(nxt)
            elif include_end:
                c[END] += 1.0
    ser = pd.Series(c, dtype=float).sort_values(ascending=False, kind="stable")
    if normalize and ser.sum() > 0:
        ser = ser / ser.sum()
    return ser


def continuation_entropy(db: SequenceDatabase, pattern, **kw) -> float:
    """Entropy (bits) of the continuation distribution of a pattern."""
    return entropy(continuation(db, pattern, **kw).to_numpy())


def continuation_table(ps: PatternSet, include_end: bool = True, top: int = 3) -> pd.DataFrame:
    """Continuation statistics of every pattern: entropy, normalized entropy, most likely next items.

    The normalized entropy divides by :math:`\\log_2` of the number of possible
    outcomes (alphabet plus end), so 0 means a deterministic continuation and 1 a
    uniform one.
    """
    if ps.db is None:
        raise ValueError("the pattern set needs its database")
    db = ps.db
    con = ps.constraints
    k_out = db.n_items + (1 if include_end else 0)
    rows = []
    for k, p in enumerate(ps.patterns):
        dist = continuation(db, p, con, include_end)
        H = entropy(dist.to_numpy())
        nxt = [f"{db.label(i) if i != END else END} ({v:.2f})" for i, v in dist.head(top).items()]
        rows.append((ps.label(k), H, H / np.log2(k_out) if k_out > 1 else 0.0,
                     dist.index[0] if len(dist) else None, float(dist.iloc[0]) if len(dist) else np.nan,
                     float(dist.get(END, 0.0)), ", ".join(nxt)))
    return pd.DataFrame(rows, columns=["pattern", "entropy", "norm_entropy", "next", "p_next", "p_end", "top_next"])


# ---------------------------------------------------------------------------
# pattern measures
# ---------------------------------------------------------------------------
def _single_support(ps: PatternSet) -> dict:
    out = {}
    con = ps.constraints
    for p in ps.patterns:
        for it in {i for e in p for i in e}:
            if it in out:
                continue
            q = ((it,),)
            try:
                out[it] = ps.support_of(q)
            except KeyError:
                out[it] = ps.db.support(q, con) if ps.db is not None else np.nan
    return out


def pattern_measures(ps: PatternSet, continuation_entropy: bool = False, timing: bool = False,
                     style: str = "arrow") -> pd.DataFrame:
    """Interestingness measures of every pattern.

    Columns: ``pattern``, ``support``, ``rel_support``, ``length``, ``size``,
    ``confidence`` :math:`c(\\varphi)`, ``cum_confidence`` :math:`\\bar c(\\varphi)`,
    ``lift`` :math:`\\sigma(\\varphi)n/(\\sigma(\\pi(\\varphi))\\sigma(\\langle y\\rangle))` of the
    last extension, ``leverage`` (same, as a difference of relative supports),
    ``n_children``, ``start``, ``added``; optionally the continuation ``entropy``
    and timing statistics (see :func:`time_statistics`).
    """
    df = ps.to_frame(style)
    n = ps.n_sequences
    single = _single_support(ps)
    sup = ps.support.astype(float)
    par_sup = sup / ps.confidence()
    last = np.array([single.get(it, np.nan) for it in ps.last_items()], dtype=float)
    L = ps.lengths
    with np.errstate(invalid="ignore", divide="ignore"):
        lift = np.where(L > 1, sup * n / (par_sup * last), np.nan)
        lev = np.where(L > 1, sup / n - (par_sup / n) * (last / n), np.nan)
    df["lift"] = lift
    df["leverage"] = lev
    df["n_children"] = [len(c) for c in ps.children()]
    if continuation_entropy:
        ct = continuation_table(ps)
        df["entropy"] = ct["entropy"].to_numpy()
        df["norm_entropy"] = ct["norm_entropy"].to_numpy()
    if timing:
        ts = time_statistics(ps)
        for col in ts.columns:
            if col != "pattern":
                df[col] = ts[col].to_numpy()
    return df


def time_statistics(ps: PatternSet) -> pd.DataFrame:
    """Span and gaps of the earliest occurrence of every pattern in every supporting sequence.

    Uses the timestamps of the database (element positions when there are none).
    Columns: ``mean_span``, ``median_span``, ``mean_gap`` (between consecutive
    matched elements) and ``std_gap``.
    """
    db = ps.db
    if db is None:
        raise ValueError("the pattern set needs its database")
    con = ps.constraints
    rows = []
    for k, p in enumerate(ps.patterns):
        spans, gaps = [], []
        for sid in ps.sids[k]:
            s = db[sid]
            t = db.times[sid] if db.times is not None else np.arange(len(s), dtype=float)
            occ = find_occurrence(s, p, con, t if con.gap_unit == "time" else None)
            if occ is None:
                continue
            tt = np.asarray(t)[occ]
            spans.append(tt[-1] - tt[0])
            gaps.extend(np.diff(tt).tolist())
        rows.append((ps.label(k), np.mean(spans) if spans else np.nan, np.median(spans) if spans else np.nan,
                     np.mean(gaps) if gaps else np.nan, np.std(gaps) if gaps else np.nan))
    return pd.DataFrame(rows, columns=["pattern", "mean_span", "median_span", "mean_gap", "std_gap"])


# ---------------------------------------------------------------------------
# contrast patterns
# ---------------------------------------------------------------------------
def contrast(ps: PatternSet, groups, positive=None, pseudocount: float = 0.5) -> pd.DataFrame:
    """Support of every pattern in two or more groups of sequences.

    Parameters
    ----------
    ps : PatternSet
    groups : str or array-like
        An attribute column of the database or one label per sequence.
    positive : label, optional
        Group compared with all others (two-group statistics); default the first label.
    pseudocount : float
        Added to the counts of the log-ratio so that it stays finite.

    Returns
    -------
    pandas.DataFrame
        Relative support per group (``supp[<label>]``), ``diff`` and ``log2_ratio``
        of the positive group against the rest, ``growth_rate`` (Dong & Li, 1999)
        and the p-value of Fisher's exact test (two-sided).
    """
    from scipy.stats import fisher_exact

    db = ps.db
    lab = np.asarray(db.attributes[groups]) if isinstance(groups, str) else np.asarray(groups)
    levels = list(pd.unique(lab))
    pos = levels[0] if positive is None else positive
    in_pos = lab == pos
    n1, n0 = int(in_pos.sum()), int((~in_pos).sum())
    df = pd.DataFrame({"pattern": ps.labels(), "support": ps.support})
    for g in levels:
        mask = lab == g
        ng = int(mask.sum())
        df[f"supp[{g}]"] = [mask[s].sum() / ng if ng else np.nan for s in ps.sids]
    a = np.array([in_pos[s].sum() for s in ps.sids], dtype=float)
    b = np.array([len(s) for s in ps.sids], dtype=float) - a
    r1, r0 = a / max(n1, 1), b / max(n0, 1)
    df["diff"] = r1 - r0
    df["log2_ratio"] = np.log2(((a + pseudocount) / (n1 + 2 * pseudocount)) / ((b + pseudocount) / (n0 + 2 * pseudocount)))
    with np.errstate(divide="ignore", invalid="ignore"):
        df["growth_rate"] = np.where(r0 > 0, r1 / r0, np.where(r1 > 0, np.inf, np.nan))
    df["p_value"] = [fisher_exact([[ai, n1 - ai], [bi, n0 - bi]])[1] for ai, bi in zip(a.astype(int), b.astype(int), strict=True)]
    df.attrs["positive"] = pos
    return df.sort_values("p_value", kind="stable").reset_index(drop=True)


# ---------------------------------------------------------------------------
# similarities between patterns
# ---------------------------------------------------------------------------
def transaction_similarity(ps: PatternSet, measure: str = "jaccard") -> np.ndarray:
    """Similarity of the supporting sequence sets of every pair of patterns.

    ``measure`` is ``"jaccard"`` (NBVFS-TM of Bántay & Abonyi, 2024), ``"dice"``,
    ``"overlap"`` (Szymkiewicz–Simpson) or ``"cosine"``.
    """
    T = ps.incidence().astype(float)
    inter = (T @ T.T).toarray()
    size = np.diag(inter).copy()
    a, b = size[:, None], size[None, :]
    with np.errstate(divide="ignore", invalid="ignore"):
        if measure == "jaccard":
            S = inter / (a + b - inter)
        elif measure == "dice":
            S = 2 * inter / (a + b)
        elif measure == "overlap":
            S = inter / np.minimum(a, b)
        elif measure == "cosine":
            S = inter / np.sqrt(a * b)
        else:
            raise ValueError(f"unknown measure {measure!r}")
    S = np.nan_to_num(S)
    np.fill_diagonal(S, 1.0)
    return S


def _lcs(a: list, b: list) -> int:
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[-1]))
        prev = cur
    return prev[-1]


def _edit(a: list, b: list) -> int:
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def content_similarity(ps: PatternSet, measure: str = "lcs") -> np.ndarray:
    """Similarity of the patterns themselves (their item strings).

    ``"lcs"``: length of the longest common subsequence divided by the longer
    length; ``"edit"``: one minus the normalized Levenshtein distance;
    ``"items"``: Jaccard similarity of the item sets.
    """
    seqs = [[i for e in p for i in e] for p in ps.patterns]
    N = len(seqs)
    S = np.eye(N)
    for i in range(N):
        for j in range(i + 1, N):
            a, b = seqs[i], seqs[j]
            if measure == "lcs":
                v = _lcs(a, b) / max(len(a), len(b))
            elif measure == "edit":
                v = 1 - _edit(a, b) / max(len(a), len(b))
            elif measure == "items":
                sa, sb = set(a), set(b)
                v = len(sa & sb) / len(sa | sb)
            else:
                raise ValueError(f"unknown measure {measure!r}")
            S[i, j] = S[j, i] = v
    return S


# ---------------------------------------------------------------------------
# pattern explosion profile
# ---------------------------------------------------------------------------
def pattern_counts(db: SequenceDatabase, min_supports, algorithm: str = "auto", **kw) -> pd.DataFrame:
    """Number of all, closed and maximal patterns for a range of minimum supports.

    Useful to choose the threshold before visualizing (the *pattern explosion*).
    """
    from .mining import mine

    rows = []
    for ms in min_supports:
        ps = mine(db, ms, algorithm=algorithm, **kw)
        rows.append((ms, len(ps), len(ps.closed()), len(ps.maximal()),
                     int(ps.lengths.max()) if len(ps) else 0))
    return pd.DataFrame(rows, columns=["min_support", "all", "closed", "maximal", "max_length"])

