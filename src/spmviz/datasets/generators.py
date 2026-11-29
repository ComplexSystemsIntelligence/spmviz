"""Generators of synthetic sequence databases with known structure.

Every generator is deterministic for a given ``random_state`` and stores the
ground truth (persona, device, scenario, planted patterns) in the attributes of
the database, so that the visualizations can be checked against it.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..data import SequenceDatabase

__all__ = [
    "make_alarm_cascades",
    "make_customer_journeys",
    "make_daily_routines",
    "make_planted_patterns",
    "make_quest",
]


def make_daily_routines(n_sequences: int = 300, random_state: int | None = 0) -> SequenceDatabase:
    """Morning-to-evening routines of three personas: early birds, commuters and remote workers.

    A small, easy-to-read example: about a dozen everyday activities, a few
    typical orders and some noise. Timestamps are hours of the day; the persona
    is stored in ``attributes["persona"]``.

    Examples
    --------
    >>> db = make_daily_routines(50, random_state=1)
    >>> db.n_sequences, "wake up" in db.alphabet
    (50, True)
    """
    rng = np.random.default_rng(random_state)
    plans = {
        "early bird": [("wake up", 5.5), ("run", 5.8), ("shower", 6.6), ("coffee", 6.9), ("breakfast", 7.0),
                       ("commute", 7.5), ("work", 8.0), ("lunch", 12.0), ("work", 13.0), ("commute", 16.5),
                       ("cook", 17.5), ("dinner", 18.5), ("read", 20.0), ("sleep", 21.5)],
        "commuter": [("wake up", 7.0), ("coffee", 7.2), ("shower", 7.4), ("commute", 8.0), ("work", 9.0),
                     ("meeting", 10.5), ("lunch", 12.5), ("work", 13.5), ("commute", 17.5), ("gym", 18.3),
                     ("dinner", 19.5), ("tv", 20.5), ("sleep", 23.0)],
        "remote worker": [("wake up", 8.0), ("coffee", 8.2), ("work", 8.5), ("meeting", 10.0), ("work", 10.5),
                          ("lunch", 12.5), ("walk", 13.2), ("work", 13.8), ("cook", 18.0), ("dinner", 19.0),
                          ("tv", 20.0), ("read", 22.0), ("sleep", 23.5)],
    }
    names = list(plans)
    p_persona = [0.3, 0.4, 0.3]
    seqs, times, attrs = [], [], []
    for _ in range(n_sequences):
        who = names[rng.choice(3, p=p_persona)]
        acts, ts = [], []
        for a, t in plans[who]:
            r = rng.random()
            if r < 0.08 and a not in ("wake up", "sleep"):
                continue  # skipped
            acts.append(a)
            ts.append(t + rng.normal(0, 0.25))
            if r > 0.96:
                acts.append(rng.choice(["coffee", "social media", "email", "snack"]))
                ts.append(ts[-1] + abs(rng.normal(0.2, 0.1)))
        # occasional swap of two neighbouring activities
        if len(acts) > 3 and rng.random() < 0.25:
            j = int(rng.integers(1, len(acts) - 2))
            acts[j], acts[j + 1] = acts[j + 1], acts[j]
        seqs.append(acts)
        times.append(np.maximum.accumulate(np.asarray(ts)))  # keep the clock monotone after a swap
        attrs.append({"persona": who})
    return SequenceDatabase(seqs, times=times, attributes=pd.DataFrame(attrs), name="daily routines")


def make_customer_journeys(n_sequences: int = 1000, random_state: int | None = 0) -> SequenceDatabase:
    """Visitor journeys in an online shop, with funnels, loops and abandonment.

    Pages: home, search, category, product, reviews, cart, checkout, payment,
    confirmation, exit. Mobile visitors browse more and convert less than
    desktop visitors; ``attributes`` hold ``device`` and ``converted``.
    Timestamps are seconds from the start of the visit.
    """
    rng = np.random.default_rng(random_state)
    P = {  # transition probabilities (desktop); mobile adds exits and loops below
        "home": {"search": 0.45, "category": 0.40, "exit": 0.15},
        "search": {"product": 0.70, "search": 0.15, "exit": 0.15},
        "category": {"product": 0.65, "category": 0.15, "exit": 0.20},
        "product": {"reviews": 0.25, "cart": 0.30, "search": 0.15, "category": 0.10, "exit": 0.20},
        "reviews": {"product": 0.45, "cart": 0.35, "exit": 0.20},
        "cart": {"checkout": 0.65, "product": 0.15, "exit": 0.20},
        "checkout": {"payment": 0.80, "cart": 0.05, "exit": 0.15},
        "payment": {"confirmation": 0.88, "exit": 0.12},
    }
    seqs, times, attrs = [], [], []
    for _ in range(n_sequences):
        mobile = rng.random() < 0.55
        page, s, t = "home", ["home"], [0.0]
        while page not in ("exit", "confirmation") and len(s) < 30:
            nxt = dict(P[page])
            if mobile:
                if "exit" in nxt:
                    nxt["exit"] *= 1.6
                if page == "product":
                    nxt["reviews"] *= 1.4
            keys = list(nxt)
            pr = np.array([nxt[k] for k in keys])
            page = keys[rng.choice(len(keys), p=pr / pr.sum())]
            s.append(page)
            t.append(t[-1] + rng.gamma(2.0, 12.0 if mobile else 18.0))
        seqs.append(s)
        times.append(np.asarray(t))
        attrs.append({"device": "mobile" if mobile else "desktop", "converted": s[-1] == "confirmation"})
    return SequenceDatabase(seqs, times=times, attributes=pd.DataFrame(attrs), name="customer journeys")


def make_alarm_cascades(n_sequences: int = 600, n_noise: int = 12, p_second: float = 0.35, p_drop: float = 0.1,
                        random_state: int | None = 0) -> SequenceDatabase:
    """Alarm floods made of interleaved cascades of parallel sub-processes.

    Four sub-processes (feed pump, reactor cooling, compressor, separator) each
    raise a characteristic cascade of alarms followed by an operator action.
    A trace contains one cascade, sometimes a second one *interleaved* with the
    first (parallel processes without labels, the setting that motivated the
    NBVFS-TM map), a few nuisance alarms, and occasionally a missing alarm.
    ``attributes["scenario"]`` lists the sub-processes of each trace;
    timestamps are seconds.
    """
    rng = np.random.default_rng(random_state)
    cascades = {
        "pump": ["P-LOWFLOW", "P-TRIP", "P-LOWPRES", "OP-PUMPSTART"],
        "cooling": ["C-HITEMP", "C-HIPRES", "C-VALVE", "OP-COOLADJ"],
        "compressor": ["K-VIB", "K-HITEMP", "K-SURGE", "OP-LOADDOWN"],
        "separator": ["S-HILEVEL", "S-LOLEVEL", "S-HILEVEL2", "OP-DRAIN"],
    }
    noise = [f"N-{k:02d}" for k in range(n_noise)]
    names = list(cascades)
    seqs, times, attrs = [], [], []
    for _ in range(n_sequences):
        k = int(rng.integers(len(names)))
        chosen = [names[k]]
        if rng.random() < p_second:
            chosen.append(names[(k + int(rng.integers(1, len(names)))) % len(names)])
        events = []
        for c, name in enumerate(chosen):
            t0 = rng.uniform(0, 60) if c else 0.0
            t = t0
            for a in cascades[name]:
                t += rng.gamma(2.0, 20.0)
                if rng.random() < p_drop and not a.startswith("OP"):
                    continue
                events.append((t, a))
        for _ in range(rng.poisson(1.2)):
            events.append((rng.uniform(0, max(e[0] for e in events)), noise[int(rng.integers(n_noise))]))
        events.sort()
        seqs.append([a for _, a in events])
        times.append(np.array([t for t, _ in events]))
        attrs.append({"scenario": "+".join(chosen), "n_processes": len(chosen)})
    return SequenceDatabase(seqs, times=times, attributes=pd.DataFrame(attrs), name="alarm cascades")


def make_planted_patterns(n_sequences: int = 500, patterns=None, prob=0.3, n_items: int = 20, length: int = 12,
                          random_state: int | None = 0) -> SequenceDatabase:
    """Random sequences with planted patterns (ground truth in the attributes).

    Every sequence has ``length`` random items; each pattern of ``patterns``
    (default: three patterns of length 3–5) is embedded at random increasing
    positions with probability ``prob`` (scalar or one per pattern).
    """
    rng = np.random.default_rng(random_state)
    alphabet = [f"i{k:02d}" for k in range(n_items)]
    if patterns is None:
        patterns = [["X1", "X2", "X3"], ["Y1", "Y2", "Y3", "Y4"], ["Z1", "Z2", "Z3", "Z4", "Z5"]]
    probs = np.broadcast_to(np.asarray(prob, dtype=float), (len(patterns),))
    seqs, attrs = [], []
    for _ in range(n_sequences):
        s = list(rng.choice(alphabet, size=length))
        have = []
        for p, pr in zip(patterns, probs, strict=True):
            if rng.random() < pr:
                pos = sorted(rng.choice(len(s) + len(p), size=len(p), replace=False))
                for it, q in zip(p, pos, strict=True):
                    s.insert(int(q), it)
                have.append("-".join(p))
        seqs.append([str(x) for x in s])
        attrs.append({"planted": ";".join(have)})
    return SequenceDatabase(seqs, attributes=pd.DataFrame(attrs), name="planted patterns")


def make_quest(n_sequences: int = 1000, n_items: int = 200, avg_elements: float = 8.0, avg_itemset: float = 2.0,
               n_patterns: int = 40, avg_pattern: float = 4.0, corruption: float = 0.25,
               random_state: int | None = 0) -> SequenceDatabase:
    """IBM Quest-style synthetic sequences of itemsets (Agrawal & Srikant, 1995).

    A pool of potentially frequent sequences is drawn with exponential weights;
    every customer sequence is filled with corrupted copies of pool sequences
    (items dropped with probability ``corruption``) and random items, until its
    Poisson length (number of elements) is reached.
    """
    rng = np.random.default_rng(random_state)
    pool = []
    for _ in range(n_patterns):
        m = max(1, rng.poisson(avg_pattern - 1) + 1)
        pool.append([sorted(set(rng.choice(n_items, size=max(1, rng.poisson(avg_itemset - 1) + 1)).tolist())) for _ in range(m)])
    w = rng.exponential(1.0, n_patterns)
    w /= w.sum()
    seqs = []
    for _ in range(n_sequences):
        target = max(1, rng.poisson(avg_elements - 1) + 1)
        s: list = []
        while len(s) < target:
            if rng.random() < 0.7:
                pat = pool[rng.choice(n_patterns, p=w)]
                for e in pat:
                    kept = [i for i in e if rng.random() > corruption]
                    if kept:
                        s.append(kept)
            else:
                s.append(sorted(set(rng.choice(n_items, size=max(1, rng.poisson(avg_itemset - 1) + 1)).tolist())))
        seqs.append(s[:target])
    return SequenceDatabase(seqs, name="Quest synthetic")
