"""Sequential rules derived from sequential patterns.

A pattern :math:`\\varphi=\\alpha\\beta` split between two of its itemsets gives
the rule :math:`\\alpha\\Rightarrow\\beta` with support :math:`\\sigma(\\varphi)`,
confidence :math:`\\sigma(\\varphi)/\\sigma(\\alpha)` and lift
:math:`n\\,\\sigma(\\varphi)/(\\sigma(\\alpha)\\,\\sigma(\\beta))` (Zaki, 2001;
Fournier-Viger et al., 2017, survey of sequential pattern mining).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..data import format_pattern

__all__ = ["sequential_rules"]


def sequential_rules(ps, min_confidence: float = 0.0, max_antecedent: int | None = None,
                     min_lift: float | None = None, style: str = "arrow") -> pd.DataFrame:
    """Rules ``antecedent ⇒ consequent`` from every split of every pattern.

    Parameters
    ----------
    ps : PatternSet
    min_confidence : float
    max_antecedent : int, optional
        Largest number of itemsets in the antecedent.
    min_lift : float, optional
    style : str
        Pattern format of the text columns.

    Returns
    -------
    pandas.DataFrame
        Columns ``antecedent``, ``consequent``, ``rule``, ``support``,
        ``rel_support``, ``confidence``, ``lift``, ``antecedent_support``,
        ``consequent_support``, ``pattern_index``; sorted by confidence then support.
    """
    labels = ps.db.labels if ps.db is not None else None
    n = ps.n_sequences
    sup = ps.support
    con = ps.constraints
    cache: dict = {}

    def support_of(q):
        if q in cache:
            return cache[q]
        try:
            v = ps.support_of(q)
        except KeyError:
            v = ps.db.support(q, con) if ps.db is not None else np.nan
        cache[q] = v
        return v

    rows = []
    for k, p in enumerate(ps.patterns):
        for cut in range(1, len(p)):
            if max_antecedent is not None and cut > max_antecedent:
                break
            a, b = p[:cut], p[cut:]
            sa, sb = support_of(a), support_of(b)
            conf = sup[k] / sa if sa else np.nan
            lift = (n * sup[k] / (sa * sb)) if (n and sa and sb) else np.nan
            if conf < min_confidence or (min_lift is not None and not lift >= min_lift):
                continue
            fa, fb = format_pattern(a, style, labels), format_pattern(b, style, labels)
            rows.append((fa, fb, f"{fa} ⇒ {fb}", int(sup[k]), sup[k] / n if n else np.nan, conf, lift,
                         int(sa), int(sb) if sb == sb else sb, k))
    df = pd.DataFrame(rows, columns=["antecedent", "consequent", "rule", "support", "rel_support",
                                     "confidence", "lift", "antecedent_support", "consequent_support",
                                     "pattern_index"])
    return df.sort_values(["confidence", "support"], ascending=False, kind="stable").reset_index(drop=True)
