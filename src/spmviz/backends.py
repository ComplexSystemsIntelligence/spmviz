"""Adapters to external sequential pattern miners.

Every adapter returns a :class:`~spmviz.PatternSet`, so the visualizations of the
package work on the results of any miner. Supporting sequence ids are taken from
the back end when it reports them (SPMF) and computed otherwise.

=================  ==============================================================
algorithm          package
=================  ==============================================================
``prefixspan-py``  ``prefixspan`` (PyPI; PrefixSpan, BIDE closed, FEAT generators, top-k)
``seq2pat``        ``seq2pat`` (Fidelity, AAAI 2022; constraint-based)
``gsppy``          ``gsppy`` (GSP with an optional Rust back end; version 5.3 returned the
                   same supports as the built-in miners but missed some patterns that
                   repeat an item, e.g. ⟨product product⟩)
``spmf``           the SPMF Java library (``spmf.jar``; more than 200 algorithms)
=================  ==============================================================
"""

from __future__ import annotations

import os
import pathlib
import shutil
import subprocess
import tempfile

import numpy as np

from .data import Constraints, SequenceDatabase
from .mining._common import resolve_min_support
from .patterns import PatternSet

__all__ = ["available", "run", "spmf_command"]


def available() -> dict:
    """Which external back ends can be used in this environment."""
    out = {}
    for name, mod in (("prefixspan-py", "prefixspan"), ("seq2pat", "sequential.seq2pat"), ("gsppy", "gsppy.gsp")):
        try:
            __import__(mod)
            out[name] = True
        except Exception:
            out[name] = False
    out["spmf"] = bool(shutil.which("java")) and bool(os.environ.get("SPMVIZ_SPMF_JAR"))
    return out


def _sids(db: SequenceDatabase, patterns: list, con: Constraints) -> list:
    return [np.flatnonzero(db.contains(p, con)) for p in patterns]


def _finish(db, patterns, support, sids, params, min_length, max_length, minsup):
    keep = [k for k, p in enumerate(patterns)
            if min_length <= sum(len(e) for e in p) <= (max_length or 10**9) and support[k] >= minsup]
    order = sorted(keep, key=lambda k: (sum(len(e) for e in patterns[k]), [str(i) for e in patterns[k] for i in e]))
    return PatternSet([patterns[k] for k in order], [support[k] for k in order],
                      None if sids is None else [sids[k] for k in order], len(db), db, params)


def run(algorithm: str, db: SequenceDatabase, min_support=0.1, max_length=None, min_length=1, top_k=None,
        min_gap=None, max_gap=None, max_span=None, gap_unit="index", **options) -> PatternSet:
    """Run an external miner and return a :class:`PatternSet` (called by :func:`spmviz.mine`)."""
    con = Constraints(min_gap, max_gap, max_span, gap_unit)
    n = len(db)
    minsup = resolve_min_support(min_support, n)
    enc = db._encoded()
    items = enc.items
    params = {"algorithm": algorithm, "min_support": min_support, "min_support_abs": minsup,
              "max_length": max_length, "min_length": min_length, "constraints": con.as_dict(), **options}
    if algorithm == "prefixspan-py":
        from prefixspan import PrefixSpan

        if not db.is_simple or not con.unconstrained:
            raise ValueError("prefixspan-py mines sequences of single items without gap constraints")
        seqs = [[e[0] for e in s] for s in enc.seqs]
        ps_ = PrefixSpan(seqs)
        ps_.minlen = min_length
        ps_.maxlen = max_length or 10**6
        flags = {"closed": options.get("closed", False), "generator": options.get("generator", False)}
        res = ps_.topk(top_k, **flags) if top_k else ps_.frequent(minsup, **flags)
        patterns = [tuple((items[c],) for c in pat) for _, pat in res]
        support = [int(f) for f, _ in res]
        return _finish(db, patterns, support, _sids(db, patterns, con), params, min_length, max_length,
                       0 if top_k else minsup)
    if algorithm == "seq2pat":
        from sequential.seq2pat import Seq2Pat

        if not db.is_simple:
            raise ValueError("seq2pat mines sequences of single items")
        seqs = [[e[0] + 1 for e in s] for s in enc.seqs]
        s2p = Seq2Pat(sequences=seqs, max_span=None)
        res = s2p.get_patterns(min_frequency=minsup)
        patterns = [tuple((items[c - 1],) for c in r[:-1]) for r in res]
        support = [int(r[-1]) for r in res]
        # seq2pat reports patterns of at least two items; add the frequent single items
        counts = db.item_support()
        for it, c in counts.items():
            if c >= minsup and ((it,),) not in patterns:
                patterns.append(((it,),))
                support.append(int(c))
        return _finish(db, patterns, support, _sids(db, patterns, con), params, min_length, max_length, minsup)
    if algorithm == "gsppy":
        from gsppy.gsp import GSP

        if not db.is_simple:
            raise ValueError("gsppy mines sequences of single items")
        seqs = [[str(e[0]) for e in s] for s in db]
        rev = {str(i): i for i in items}
        levels = GSP(seqs).search(min_support=minsup / n, max_k=None if max_length is None else max_length + 1)
        patterns, support = [], []
        for lev in levels:
            for pat, c in lev.items():
                patterns.append(tuple((rev[x],) for x in pat))
                support.append(int(c))
        return _finish(db, patterns, support, _sids(db, patterns, con), params, min_length, max_length, minsup)
    if algorithm == "spmf":
        return _run_spmf(db, minsup, max_length, min_length, con, params, **options)
    raise ValueError(f"unknown back end {algorithm!r}")


def spmf_command(jar: str, algorithm: str, infile: str, outfile: str, min_support_rel: float,
                 max_length: int | None = None, min_length: int = 1, max_gap: int | None = None,
                 args: list | None = None) -> list[str]:
    """The SPMF command line for an algorithm.

    Parameter orders are those of the SPMF documentation: ``CM-SPAM`` (and
    ``SPAM``-like): ``minsup minlen maxlen required_items maxgap show_sids``;
    ``PrefixSpan``: ``minsup minlen maxlen show_sids``. Other algorithms need
    explicit ``args`` (everything after the minimum support).
    """
    ms = f"{100 * min_support_rel:.6g}%"
    if args is not None:
        tail = [str(a) for a in args]
    elif algorithm == "CM-SPAM":
        tail = [str(min_length), str(max_length or 1000), "", str(max_gap or 1000), "true"]
    elif algorithm == "PrefixSpan":
        if max_gap is not None:
            raise ValueError("SPMF PrefixSpan has no gap constraint; use CM-SPAM")
        tail = [str(min_length), str(max_length or 1000), "true"]
    else:
        raise ValueError(f"give the SPMF arguments of {algorithm!r} with spmf_args=[...]")
    return ["java", "-jar", str(jar), "run", algorithm, str(infile), str(outfile), ms, *tail]


def _run_spmf(db, minsup, max_length, min_length, con, params, jar=None, spmf_algorithm="CM-SPAM", spmf_args=None,
              timeout=None, **_):
    from .io import read_patterns, write_spmf

    jar = jar or os.environ.get("SPMVIZ_SPMF_JAR")
    if not jar or not pathlib.Path(jar).exists():
        raise FileNotFoundError("pass jar='path/to/spmf.jar' or set SPMVIZ_SPMF_JAR (download from the SPMF web site)")
    if not con.unconstrained and con.max_span is not None:
        raise ValueError("span constraints are not mapped to SPMF")
    enc = db._encoded()
    coded = SequenceDatabase([[tuple(c + 1 for c in e) for e in s] for s in enc.seqs])
    with tempfile.TemporaryDirectory() as tmp:
        fin, fout = pathlib.Path(tmp) / "in.txt", pathlib.Path(tmp) / "out.txt"
        write_spmf(coded, fin)
        cmd = spmf_command(jar, spmf_algorithm, fin, fout, minsup / len(db), max_length, min_length,
                           None if con.max_gap is None else int(con.max_gap), spmf_args)
        subprocess.run(cmd, check=True, capture_output=True, timeout=timeout)
        raw = read_patterns(fout)
    patterns = [tuple(tuple(enc.items[c - 1] for c in e) for e in p) for p in raw.patterns]
    sids = raw._sids if raw.has_sids else None
    params = {**params, "spmf_algorithm": spmf_algorithm}
    return _finish(db, patterns, list(raw.support), sids if sids is not None else _sids(db, patterns, con), params,
                   min_length, max_length, minsup)
