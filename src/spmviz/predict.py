"""Next-event prediction from frequent sequences (online scenario matching).

An unfinished event sequence (an alarm flood in progress, a session on a web
site) is matched against the frequent sequences: the longest suffix of the
observed events that is itself a frequent sequence becomes the *context*, and
its one-event extensions, weighted by their confidence, predict what comes next
(Bántay, Sas, Dörgő & Abonyi, 2023, scenario prediction from frequent event
patterns; Fournier-Viger et al., 2015, sequence prediction).
"""

from __future__ import annotations

import pandas as pd

from .data import as_pattern, format_pattern
from .measures import END, continuation
from .patterns import PatternSet

__all__ = ["match_context", "predict_next"]


def match_context(ps: PatternSet, observed, min_children: int = 1):
    """Longest suffix of ``observed`` that is a pattern of ``ps`` with at least ``min_children`` extensions.

    Returns the pattern index or -1.
    """
    obs = ps.db.pattern(observed) if ps.db is not None else as_pattern(observed)
    for start in range(len(obs)):
        ctx = obs[start:]
        try:
            k = ps.index_of(ctx)
        except KeyError:
            continue
        if len(ps.children(k)) >= min_children:
            return k
    return -1


def predict_next(source, observed, k: int = 5, min_support: int = 2) -> pd.DataFrame:
    """Most likely next events after an observed partial sequence.

    Parameters
    ----------
    source : PatternSet or SequenceDatabase
        With a pattern set, the extensions of the matched context are ranked by
        confidence; with a database, the empirical continuation of the longest
        suffix seen at least ``min_support`` times is used (end of sequence included).
    observed : pattern
        The events seen so far.
    k : int

    Returns
    -------
    pandas.DataFrame
        Columns ``next``, ``probability`` (confidence), ``support``, ``context``.
    """
    from .data import SequenceDatabase

    if isinstance(source, PatternSet):
        j = match_context(source, observed)
        if j < 0:
            return pd.DataFrame(columns=["next", "probability", "support", "context"])
        ch = source.children(j)
        conf = source.confidence()
        lab = source.db.label if source.db is not None else str
        rows = [(lab(source.last_items()[c]), float(conf[c]), int(source.support[c]), source.label(j)) for c in ch
                if len(source.patterns[c]) == len(source.patterns[j]) + 1]
        df = pd.DataFrame(rows, columns=["next", "probability", "support", "context"])
        return df.sort_values("probability", ascending=False, kind="stable").head(k).reset_index(drop=True)
    if not isinstance(source, SequenceDatabase):
        raise TypeError("source must be a PatternSet or a SequenceDatabase")
    db = source
    obs = db.pattern(observed)
    from .data import Constraints

    con = Constraints(max_gap=1)
    for start in range(len(obs)):
        ctx = obs[start:]
        if db.support(ctx, con) >= min_support:
            dist = continuation(db, ctx, con, normalize=False)
            tot = dist.sum()
            rows = [((db.label(i) if i != END else END), v / tot, int(round(v)), format_pattern(ctx, "arrow", db.labels))
                    for i, v in dist.head(k).items()]
            return pd.DataFrame(rows, columns=["next", "probability", "support", "context"])
    return pd.DataFrame(columns=["next", "probability", "support", "context"])
