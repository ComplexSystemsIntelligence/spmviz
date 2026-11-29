"""Download the benchmark sequence databases of the sequential pattern mining literature.

The files are distributed by the SPMF library (Fournier-Viger et al., 2016) and
cached in ``~/spmviz_data`` (or ``$SPMVIZ_DATA``). When the SPMF site is not
reachable, mirrors kept in public research repositories on GitHub are tried.
The data are not redistributed with the package; their terms are those of the
original sources listed in :data:`SPMF_BENCHMARKS`.
"""

from __future__ import annotations

import os
import pathlib
import urllib.request

import pandas as pd

from ..data import SequenceDatabase

__all__ = ["SPMF_BENCHMARKS", "benchmark_table", "fetch_spmf", "get_data_home"]

_SPMF = "https://www.philippe-fournier-viger.com/spmf/publicdatasets/"
_GH = "https://raw.githubusercontent.com/"

#: name -> metadata (statistics as stated by the SPMF data page; sources)
SPMF_BENCHMARKS: dict = {
    "BIBLE": {"file": "BIBLE.txt", "sequences": 36369, "items": 13905, "avg_length": 21.6,
              "source": "the Bible, one sentence per sequence, words as items",
              "mirrors": [_GH + "DSI-Lab1/TaSRM/main/datasets/BIBLE.txt"], "labels": "bible_with_items.txt"},
    "BMS1": {"file": "BMS1_spmf", "sequences": 59601, "items": 497, "avg_length": 2.42,
             "source": "BMS-WebView-1 (Gazelle) click streams, KDD Cup 2000",
             "mirrors": [_GH + "DSI-Lab1/TaSRM/main/datasets/BMS1.txt"]},
    "BMS2": {"file": "BMS2.txt", "sequences": 77512, "items": 3340, "avg_length": 4.62,
             "source": "BMS-WebView-2 (Gazelle) click streams, KDD Cup 2000",
             "mirrors": [_GH + "DSI-Lab1/TALENT/main/datasets/BMSWebView2.txt"]},
    "FIFA": {"file": "FIFA.txt", "sequences": 20450, "items": 2990, "avg_length": 34.74,
             "source": "click streams of the FIFA World Cup 1998 web site",
             "mirrors": [_GH + "DSI-Lab1/SUMU/main/data/husp_FIFA.txt"]},
    "KOSARAK10K": {"file": "Kosarak10k.txt", "sequences": 10000, "items": None, "avg_length": None,
                   "source": "first 10,000 click streams of the Hungarian news portal kosarak (FIMI repository)",
                   "mirrors": [_GH + "HNUSCS-DMLab/TAUSPM/main/input/Kosarak0.txt"]},
    "LEVIATHAN": {"file": "LEVIATHAN.txt", "sequences": 5834, "items": 9025, "avg_length": 33.8,
                  "source": "T. Hobbes, Leviathan (1651), one sentence per sequence",
                  "mirrors": [_GH + "DSI-Lab1/TALENT/main/datasets/Leviathan.txt"], "labels": "leviathan_with_items.txt"},
    "MSNBC": {"file": "MSNBC.txt", "sequences": 31790, "items": 17, "avg_length": 13.23,
              "source": "page-category click streams of msnbc.com (UCI repository), short sequences removed",
              "mirrors": []},
    "SIGN": {"file": "SIGN.txt", "sequences": 730, "items": 267, "avg_length": 52.0,
             "source": "American Sign Language utterances (Boston University ASLLRP)",
             "mirrors": [_GH + "DSI-Lab1/TaSRM/main/datasets/SIGN.txt"]},
    "BIKE": {"file": "BIKE.txt", "sequences": 21078, "items": 67, "avg_length": 7.27,
             "source": "stations of shared-bike trips, Los Angeles Metro Bike Share (Kaggle)",
             "mirrors": [_GH + "DSI-Lab1/TALENT/main/datasets/BIKE.txt"]},
}


def get_data_home(data_home: str | os.PathLike | None = None) -> pathlib.Path:
    """Cache directory of the downloaded benchmarks (created when missing)."""
    p = pathlib.Path(data_home or os.environ.get("SPMVIZ_DATA", pathlib.Path.home() / "spmviz_data"))
    p.mkdir(parents=True, exist_ok=True)
    return p


def benchmark_table() -> pd.DataFrame:
    """The benchmarks known to :func:`fetch_spmf` with their published statistics."""
    rows = [(k, v["sequences"], v["items"], v["avg_length"], v["source"]) for k, v in SPMF_BENCHMARKS.items()]
    return pd.DataFrame(rows, columns=["name", "sequences", "items", "avg_length", "source"])


def _download(urls: list[str], target: pathlib.Path, timeout: float) -> str:
    errors = []
    for url in urls:
        try:
            with urllib.request.urlopen(url, timeout=timeout) as r:  # noqa: S310 - fixed https URLs
                data = r.read()
            if not data.strip():
                raise OSError("empty file")
            target.write_bytes(data)
            return url
        except Exception as exc:  # try the next mirror
            errors.append(f"{url}: {exc}")
    raise OSError("could not download the file:\n  " + "\n  ".join(errors))


def fetch_spmf(name: str, data_home=None, labels: bool = True, timeout: float = 60.0,
               download: bool = True) -> SequenceDatabase:
    """Load a benchmark sequence database (downloaded once, then read from the cache).

    Parameters
    ----------
    name : str
        One of ``BIBLE``, ``BMS1``, ``BMS2``, ``FIFA``, ``KOSARAK10K``,
        ``LEVIATHAN``, ``MSNBC``, ``SIGN``, ``BIKE`` (case-insensitive).
    data_home : path, optional
        Cache directory (default ``~/spmviz_data`` or ``$SPMVIZ_DATA``).
    labels : bool
        For BIBLE and LEVIATHAN, also fetch the word list so that items print as words.
    download : bool
        If False, only read from the cache.

    Returns
    -------
    SequenceDatabase
        Utility annotations of mirror files (``item[utility]``) are dropped.
    """
    from ..io import read_spmf

    key = name.upper()
    if key not in SPMF_BENCHMARKS:
        raise KeyError(f"unknown benchmark {name!r}; choose from {sorted(SPMF_BENCHMARKS)}")
    meta = SPMF_BENCHMARKS[key]
    home = get_data_home(data_home)
    target = home / f"{key}.txt"
    if not target.exists():
        if not download:
            raise FileNotFoundError(target)
        _download([_SPMF + meta["file"]] + list(meta["mirrors"]), target, timeout)
    db = read_spmf(target, name=key)
    if labels and meta.get("labels"):
        lab_file = home / meta["labels"]
        try:
            if not lab_file.exists() and download:
                _download([_SPMF + meta["labels"]], lab_file, timeout)
            if lab_file.exists():
                words = read_spmf(lab_file).labels
                if words:
                    db.labels = words
        except OSError:
            pass
    return db
