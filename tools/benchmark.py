"""Benchmark of the built-in miners on the SPMF benchmark databases.

Usage: python tools/benchmark.py [--out book/data/benchmark.csv]

Downloads the databases with spmviz.datasets.fetch_spmf (cached), mines them at
the thresholds below with every built-in algorithm and with the prefixspan
package (PyPI) as an external reference, checks that all results are identical,
and writes runtimes and pattern counts.
"""

from __future__ import annotations

import argparse
import pathlib
import platform
import time

import pandas as pd

import spmviz as sv

CASES = [  # name, relative minimum support, max length, algorithms
    ("SIGN", 0.40, 6, ["prefixspan", "cmspam", "spam", "spade", "prefixspan-py"]),
    ("LEVIATHAN", 0.10, 6, ["prefixspan", "cmspam", "spam", "spade", "prefixspan-py"]),
    ("BIKE", 0.01, 6, ["prefixspan", "cmspam", "spam", "spade", "prefixspan-py"]),
    ("BMS1", 0.002, 6, ["prefixspan", "cmspam", "spam", "spade", "prefixspan-py"]),
    ("KOSARAK10K", 0.01, 6, ["prefixspan", "cmspam", "spam", "spade", "prefixspan-py"]),
    ("FIFA", 0.15, 6, ["prefixspan", "cmspam", "spam", "spade", "prefixspan-py"]),
    ("BIBLE", 0.10, 6, ["prefixspan", "cmspam", "spam", "spade", "prefixspan-py"]),
]


def main(out: str) -> pd.DataFrame:
    rows = []
    for name, ms, maxlen, algs in CASES:
        db = sv.datasets.fetch_spmf(name, labels=False)
        st = db.stats()
        ref = None
        for alg in algs:
            if alg == "prefixspan-py" and (not db.is_simple or st["n_elements"] > 300_000):
                continue  # pure-Python reference: single items only, and slow on large databases
            t0 = time.perf_counter()
            ps = sv.mine(db, ms, algorithm=alg, max_length=maxlen)
            dt = time.perf_counter() - t0
            got = dict(zip(ps.patterns, ps.support))
            same = True if ref is None else (got == ref)
            ref = ref or got
            rows.append({"database": name, "sequences": int(st["n_sequences"]), "items": int(st["n_items"]),
                         "avg_length": round(float(st["avg_length"]), 2), "min_support": ms, "max_length": maxlen,
                         "algorithm": alg, "patterns": len(ps), "seconds": round(dt, 3), "identical": same})
            print(rows[-1], flush=True)
        # gap-constrained run (max_gap = 1, contiguous patterns)
        for alg in ["prefixspan", "cmspam", "gsp"]:
            if alg == "gsp" and name in ("BIBLE", "BMS1", "KOSARAK10K"):
                continue
            t0 = time.perf_counter()
            ps = sv.mine(db, ms / 2, algorithm=alg, max_length=maxlen, max_gap=1)
            dt = time.perf_counter() - t0
            rows.append({"database": name, "sequences": int(st["n_sequences"]), "items": int(st["n_items"]),
                         "avg_length": round(float(st["avg_length"]), 2), "min_support": ms / 2, "max_length": maxlen,
                         "algorithm": alg + " (max_gap=1)", "patterns": len(ps), "seconds": round(dt, 3), "identical": None})
            print(rows[-1], flush=True)
    df = pd.DataFrame(rows)
    df.attrs["platform"] = f"{platform.python_implementation()} {platform.python_version()}, {platform.machine()}"
    p = pathlib.Path(out)
    p.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(p, index=False)
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="book/data/benchmark.csv")
    main(ap.parse_args().out)
