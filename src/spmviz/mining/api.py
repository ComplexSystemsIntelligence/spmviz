"""One entry point for every miner: :func:`mine`."""

from __future__ import annotations

from ..data import SequenceDatabase
from ..patterns import PatternSet
from .gsp import gsp
from .prefixspan import prefixspan
from .spade import spade
from .spam import cmspam, spam

__all__ = ["ALGORITHMS", "mine", "topk"]

ALGORITHMS = {
    "prefixspan": prefixspan,
    "cmspam": cmspam,
    "spam": spam,
    "spade": spade,
    "gsp": gsp,
}

EXTERNAL = ("prefixspan-py", "seq2pat", "gsppy", "spmf")


def _as_db(data) -> SequenceDatabase:
    if isinstance(data, SequenceDatabase):
        return data
    return SequenceDatabase(data)


def mine(
    db,
    min_support: float | int = 0.1,
    algorithm: str = "auto",
    max_length: int | None = None,
    min_length: int = 1,
    min_gap: float | None = None,
    max_gap: float | None = None,
    max_span: float | None = None,
    gap_unit: str = "index",
    top_k: int | None = None,
    closed: bool = False,
    maximal: bool = False,
    generators: bool = False,
    **backend_options,
) -> PatternSet:
    """Mine frequent sequential patterns.

    Parameters
    ----------
    db : SequenceDatabase or list of sequences
    min_support : float or int
        Relative (float in (0, 1]) or absolute (int) minimum support.
    algorithm : str
        ``"auto"`` (default: CM-SPAM, or PrefixSpan for top-k, span and time
        constraints), a built-in miner (``"prefixspan"``, ``"cmspam"``,
        ``"spam"``, ``"spade"``, ``"gsp"``) or an external back end
        (``"prefixspan-py"``, ``"seq2pat"``, ``"gsppy"``, ``"spmf"``; see
        :mod:`spmviz.backends`).
    max_length, min_length : int
        Bounds on the number of items.
    min_gap, max_gap, max_span, gap_unit
        Occurrence constraints; ``max_gap=1`` keeps adjacent elements only.
    top_k : int, optional
        The ``top_k`` most frequent patterns (PrefixSpan).
    closed, maximal, generators : bool
        Keep only closed, maximal or generator patterns (post-processing).
    **backend_options
        Passed to an external back end (e.g. ``jar=`` and ``spmf_algorithm=`` for SPMF).

    Returns
    -------
    PatternSet

    Examples
    --------
    >>> import spmviz as sv
    >>> db = sv.SequenceDatabase(["abcd", "abd", "acd", "bd"])
    >>> ps = sv.mine(db, min_support=0.75)
    >>> ps.labels()
    ['a', 'b', 'd', 'a → d', 'b → d']
    >>> sv.mine(db, 0.5, closed=True).labels()
    ['d', 'a → d', 'b → d', 'a → b → d', 'a → c → d']
    """
    db = _as_db(db)
    if sum([closed, maximal, generators]) > 1:
        raise ValueError("choose at most one of closed, maximal and generators")
    con = {"min_gap": min_gap, "max_gap": max_gap, "max_span": max_span, "gap_unit": gap_unit}
    constrained = max_gap is not None or max_span is not None or min_gap not in (None, 1) or gap_unit != "index"
    if algorithm == "auto":  # CM-SPAM unless a constraint needs pattern growth (see the benchmark chapter)
        algorithm = "prefixspan" if (top_k or max_span is not None or gap_unit != "index") else "cmspam"
    if algorithm in EXTERNAL:
        from .. import backends

        ps = backends.run(algorithm, db, min_support=min_support, max_length=max_length,
                          min_length=min_length, top_k=top_k, **con, **backend_options)
    elif algorithm in ALGORITHMS:
        if top_k and algorithm != "prefixspan":
            raise ValueError("top_k is implemented by the 'prefixspan' algorithm")
        f = ALGORITHMS[algorithm]
        kw = {"max_length": max_length, "min_length": min_length}
        if algorithm in ("prefixspan", "gsp"):
            kw.update(con)
        elif algorithm in ("cmspam", "spam"):
            if max_span is not None or gap_unit != "index":
                raise ValueError(f"{algorithm} supports min_gap/max_gap in index units only")
            kw.update(min_gap=min_gap, max_gap=max_gap)
        elif constrained:
            raise ValueError("spade does not support gap or span constraints")
        if algorithm == "prefixspan":
            kw["top_k"] = top_k
        ps = f(db, min_support, **kw)
    else:
        raise ValueError(f"unknown algorithm {algorithm!r}")
    if closed:
        ps = ps.closed()
    elif maximal:
        ps = ps.maximal()
    elif generators:
        ps = ps.generators()
    if closed or maximal or generators:
        ps.params["filter"] = "closed" if closed else ("maximal" if maximal else "generators")
    return ps


def topk(db, k: int = 20, min_support: float | int = 1, **kw) -> PatternSet:
    """The ``k`` most frequent patterns (ties at the k-th support kept)."""
    return mine(db, min_support=min_support, top_k=k, algorithm="prefixspan", **kw)
