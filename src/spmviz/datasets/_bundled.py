"""Small data sets shipped with the package."""

from __future__ import annotations

import json
from importlib import resources

import numpy as np
import pandas as pd

from ..data import SequenceDatabase

__all__ = [
    "load_agrawal_srikant",
    "load_alarm_log",
    "load_chess_openings",
    "load_clickstream",
    "load_melodies",
    "load_prefixspan_example",
]


def _path(name: str):
    return resources.files("spmviz.datasets") / "data" / name


def load_prefixspan_example() -> SequenceDatabase:
    """The four-sequence example database of the PrefixSpan paper (Pei et al., 2001/2004).

    ``<a(abc)(ac)d(cf)>``, ``<(ad)c(bc)(ae)>``, ``<(ef)(ab)(df)cb>``, ``<eg(af)cbc>``
    — the standard textbook example of sequences of itemsets (also the
    ``contextPrefixSpan`` file of SPMF).

    Examples
    --------
    >>> db = load_prefixspan_example()
    >>> db.support("a (b c)"), db.support("(a b) c")
    (2, 2)
    """
    seqs = [
        ["a", ("a", "b", "c"), ("a", "c"), "d", ("c", "f")],
        [("a", "d"), "c", ("b", "c"), ("a", "e")],
        [("e", "f"), ("a", "b"), ("d", "f"), "c", "b"],
        ["e", "g", ("a", "f"), "c", "b", "c"],
    ]
    return SequenceDatabase(seqs, ids=[10, 20, 30, 40], name="PrefixSpan example")


def load_agrawal_srikant() -> SequenceDatabase:
    """The customer-sequence example of Agrawal & Srikant (1995), *Mining sequential patterns*.

    Five customers with items 10–90; at 25% minimum support (two customers) the
    maximal sequential patterns are ``<(30)(90)>`` and ``<(30)(40 70)>``.

    Examples
    --------
    >>> db = load_agrawal_srikant()
    >>> import spmviz as sv
    >>> sv.mine(db, 2, maximal=True).labels("angle")
    ['⟨30 90⟩', '⟨30 (40 70)⟩']
    """
    seqs = [
        [30, 90],
        [(10, 20), 30, (40, 60, 70)],
        [(30, 50, 70)],
        [30, (40, 70), 90],
        [90],
    ]
    return SequenceDatabase(seqs, ids=[1, 2, 3, 4, 5], name="Agrawal-Srikant customers")


def load_alarm_log(as_frame: bool = False, times: bool = True, labels: bool = True):
    """Alarm and operator-action log of an industrial hydrofluoric-acid alkylation plant.

    The anonymized log of Bántay & Abonyi (2024), from the repository of the
    NbVFS paper: 28,536 events in 3,956 traces (event chains separated by quiet
    periods), September–December 2020. Event codes 100–499 are alarms, codes
    above 1000 operator actions; with ``labels=True`` they print as ``A300`` and
    ``O1198``.

    Parameters
    ----------
    as_frame : bool
        Return the event table (columns ``trace``, ``tag``, ``kind``,
        ``timestamp``, ``event``) instead of a database.
    times : bool
        Keep the timestamps (seconds) in the database.
    labels : bool

    Returns
    -------
    SequenceDatabase or pandas.DataFrame
    """
    df = pd.read_csv(_path("alarm_log.csv.gz"), parse_dates=["timestamp"])
    if as_frame:
        return df
    lab = {int(e): (f"A{e}" if e < 1000 else f"O{e}") for e in df["event"].unique()} if labels else None
    return SequenceDatabase.from_event_log(df, case="trace", activity="event", timestamp="timestamp" if times else None,
                                           labels=lab, name="alarm log")


def load_clickstream(as_frame: bool = False, codes: bool = True, times: bool = True):
    """Click sessions on a web portal of the Dutch Employee Insurance Agency (UWV).

    Part of the BPI Challenge 2016 click data, as used by Bántay & Abonyi (2024):
    343 sessions over 14 services of the unemployment benefit application.
    With ``codes=True`` the services are coded 0–13 in order of first appearance
    (the coding of the paper) and the service names become the labels. The
    clicks keep the order of the original file, as in the paper; a few
    timestamps are recorded with minute resolution only, so six sessions are not
    in strict time order.
    """
    df = pd.read_csv(_path("clickstream.csv.gz"))
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    if as_frame:
        return df
    services = pd.unique(df["service"]).tolist()
    if codes:
        code = {s: k for k, s in enumerate(services)}
        df = df.assign(code=df["service"].map(code))
        return SequenceDatabase.from_event_log(df, case="session", activity="code",
                                               timestamp="timestamp" if times else None, sort=False,
                                               labels={k: s for s, k in code.items()}, name="UWV clickstream")
    return SequenceDatabase.from_event_log(df, case="session", activity="service",
                                           timestamp="timestamp" if times else None, sort=False, name="UWV clickstream")


def load_melodies(unit: str = "phrase") -> SequenceDatabase:
    """Melodies of 13 well-known public-domain songs as note sequences.

    ``unit="phrase"`` makes every phrase a sequence (song title as attribute),
    ``unit="song"`` concatenates the phrases. Notes are letter names; a suffix 3
    or 5 marks the octave below or above. Pitches only — rhythm is left out.
    """
    data = json.loads(_path("melodies.json").read_text(encoding="utf-8"))
    seqs, attrs = [], []
    for title, d in data.items():
        if unit == "song":
            seqs.append(" ".join(d["phrases"]).split())
            attrs.append({"song": title, "origin": d["origin"]})
        else:
            for k, ph in enumerate(d["phrases"]):
                seqs.append(ph.split())
                attrs.append({"song": title, "phrase": k + 1, "origin": d["origin"]})
    return SequenceDatabase(seqs, attributes=pd.DataFrame(attrs), name="melodies")


def load_chess_openings(n_games: int = 2000, random_state: int | None = 0, max_plies: int | None = None) -> SequenceDatabase:
    """Synthetic chess games drawn from a small opening book of 33 main lines.

    Each game follows one main line (chosen with illustrative popularity
    weights, not real statistics) and leaves theory after a random number of
    plies (at least four). Moves are in standard algebraic notation; the
    attributes hold the opening name, its family (open game, Sicilian,
    semi-open, closed, Indian, flank) and a synthetic result.
    """
    book = json.loads(_path("chess_openings.json").read_text(encoding="utf-8"))
    rng = np.random.default_rng(random_state)
    w = np.array([b["weight"] for b in book], dtype=float)
    w /= w.sum()
    # synthetic result probabilities by family (white win, draw, black win)
    pres = {"open game": (0.38, 0.36, 0.26), "Sicilian": (0.37, 0.28, 0.35), "semi-open": (0.39, 0.33, 0.28),
            "closed": (0.36, 0.42, 0.22), "Indian": (0.37, 0.37, 0.26), "flank": (0.36, 0.38, 0.26)}
    seqs, attrs = [], []
    for _ in range(n_games):
        b = book[rng.choice(len(book), p=w)]
        moves = b["moves"].split()
        L = int(rng.integers(4, len(moves) + 1))
        if max_plies:
            L = min(L, max_plies)
        seqs.append(moves[:L])
        res = rng.choice(["1-0", "1/2-1/2", "0-1"], p=pres[b["family"]])
        attrs.append({"opening": b["name"], "family": b["family"], "result": res})
    return SequenceDatabase(seqs, attributes=pd.DataFrame(attrs), name="chess openings")
