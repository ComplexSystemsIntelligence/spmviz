import random

import numpy as np
import pytest

import spmviz as sv
from spmviz.data import Constraints, find_occurrence


def brute(db, minsup, maxlen, con):
    alpha, res = db.alphabet, {}

    def gen(prefix, length):
        if length >= maxlen:
            return
        exts = []
        for it in alpha:
            exts.append(prefix + ((it,),))
            if prefix and it > prefix[-1][-1]:
                exts.append(prefix[:-1] + (prefix[-1] + (it,),))
        for p in exts:
            sids = [i for i, s in enumerate(db)
                    if find_occurrence(s, p, con, None if db.times is None else db.times[i]) is not None]
            if len(sids) >= minsup:
                res[p] = sids
                gen(p, length + 1)

    gen((), 0)
    return res


def random_db(rng, itemsets, times=False):
    seqs, ts = [], []
    for _ in range(rng.randint(4, 8)):
        L = rng.randint(1, 6)
        s = []
        for _ in range(L):
            if itemsets and rng.random() < 0.4:
                s.append(tuple(rng.sample("abcd", rng.randint(1, 3))))
            else:
                s.append(rng.choice("abcde"))
        seqs.append(s)
        ts.append(sorted(rng.sample(range(20), L)))
    return sv.SequenceDatabase(seqs, times=ts if times else None)


@pytest.mark.parametrize("seed", range(20))
def test_all_algorithms_match_bruteforce(seed):
    rng = random.Random(seed)
    db = random_db(rng, itemsets=seed % 2 == 1)
    maxgap = [None, 1, 2, None][seed % 4]
    ref = brute(db, 2, 4, Constraints(max_gap=maxgap))
    for alg in ["prefixspan", "cmspam", "spam", "spade", "gsp"]:
        if alg == "spade" and maxgap is not None:
            continue
        kw = {} if maxgap is None else {"max_gap": maxgap}
        ps = sv.mine(db, 2, algorithm=alg, max_length=4, **kw)
        assert {p: list(s) for p, s in zip(ps.patterns, ps.sids)} == ref, alg


@pytest.mark.parametrize("seed", range(8))
def test_time_and_span_constraints(seed):
    rng = random.Random(100 + seed)
    db = random_db(rng, itemsets=False, times=True)
    con = Constraints(max_gap=4, max_span=7, min_gap=1 if seed % 2 else None, gap_unit="time")
    ref = brute(db, 2, 4, con)
    for alg in ["prefixspan", "gsp"]:
        ps = sv.mine(db, 2, algorithm=alg, max_length=4, **con.as_dict())
        assert {p: list(s) for p, s in zip(ps.patterns, ps.sids)} == ref


def test_min_support_resolution(small_db):
    from spmviz.mining._common import resolve_min_support

    assert resolve_min_support(0.5, 6) == 3
    assert resolve_min_support(0.34, 6) == 3
    assert resolve_min_support(2, 6) == 2
    with pytest.raises(ValueError):
        resolve_min_support(1.5, 6)
    with pytest.raises(ValueError):
        resolve_min_support(0, 6)
    with pytest.raises(TypeError):
        resolve_min_support(True, 6)


def test_mine_docs_example():
    db = sv.SequenceDatabase(["abcd", "abd", "acd", "bd"])
    assert sv.mine(db, 0.75).labels() == ["a", "b", "d", "a → d", "b → d"]
    assert sv.mine(db, 0.5, closed=True).labels() == ["d", "a → d", "b → d", "a → b → d", "a → c → d"]


def test_topk(cascades):
    full = sv.mine(cascades, 1, max_length=3)
    k = 15
    tk = sv.topk(cascades, k, max_length=3)
    kth = np.sort(full.support)[::-1][k - 1]
    expected = {p for p, s in zip(full.patterns, full.support) if s >= kth}
    assert set(tk.patterns) == expected


def test_closed_maximal_generators():
    db = sv.datasets.load_agrawal_srikant()
    assert sv.mine(db, 2, maximal=True).labels("angle") == ["⟨30 90⟩", "⟨30 (40 70)⟩"]
    ps = sv.mine(sv.SequenceDatabase(["abc", "abc", "ab"]), 2)
    assert set(ps.closed().labels()) == {"a → b", "a → b → c"}
    assert set(ps.generators().labels()) == {"a", "b", "c"}
    with pytest.raises(ValueError):
        sv.mine(db, 2, closed=True, maximal=True)


def test_paper_reproduction():
    """Bántay & Abonyi (2024): CM-SPAM, minsup 1%, max gap 1 (clicks) and 2 (alarms)."""
    click = sv.datasets.load_clickstream()
    ps = sv.mine(click, 0.01, algorithm="cmspam", max_gap=1, max_length=10)
    assert len(ps) == 241 and ps.lengths.max() == 8          # paper: 242 patterns, lengths 1-8
    alarm = sv.datasets.load_alarm_log()
    ps2 = sv.mine(alarm, 0.01, algorithm="cmspam", max_gap=2, max_length=10)
    assert len(ps2) == 421 and ps2.lengths.max() == 6        # paper: 420 patterns, lengths 1-6


def test_errors(small_db):
    with pytest.raises(ValueError):
        sv.mine(small_db, 2, algorithm="spade", max_gap=1)
    with pytest.raises(ValueError):
        sv.mine(small_db, 2, algorithm="cmspam", max_span=3)
    with pytest.raises(ValueError):
        sv.mine(small_db, 2, algorithm="nope")
    with pytest.raises(ValueError):
        sv.mine(small_db, 2, algorithm="gsp", top_k=3)
    with pytest.raises(ValueError):
        sv.prefixspan(small_db, 2, gap_unit="time", max_gap=1)


def test_rules(ps_cascades):
    r = ps_cascades.rules(min_confidence=0.5)
    assert {"antecedent", "consequent", "confidence", "lift"} <= set(r.columns)
    assert (r["confidence"] >= 0.5).all()
    assert r["confidence"].is_monotonic_decreasing


def test_episodes_winepi_minepi():
    ep = sv.mine_episodes(list("abcabcabd"), window=3, min_frequency=0.2)
    k = ep.index_of("a b")
    assert ep.frequency[k] == pytest.approx(6 / 11)
    assert ep.support[k] == 3
    assert ep.occurrences[k].tolist() == [[0, 1], [3, 4], [6, 7]]
    mn = sv.mine_episodes(list("abcabcabd"), window=3, min_count=3)
    assert "a → b" in mn.labels() and "a → c" not in mn.labels()  # only two minimal occurrences of a→c
    par = sv.mine_episodes(list("abcabcabd"), window=2, min_frequency=0.2, kind="parallel")
    assert "(a, b)" in par.labels()
    assert "frequency" in ep.to_frame().columns
    with pytest.raises(ValueError):
        sv.mine_episodes(list("ab"), window=2)


def test_episode_frequency_bruteforce():
    rng = np.random.default_rng(0)
    ev = list(rng.choice(list("abc"), size=30))
    w = 4
    ep = sv.mine_episodes(ev, window=w, min_frequency=0.01, max_length=3)
    starts = range(-w + 1, 30)
    for k, p in enumerate(ep.patterns):
        cnt = 0
        for s in starts:
            win = [ev[t] for t in range(max(s, 0), min(s + w, 30))]
            if find_occurrence(win, p) is not None:
                cnt += 1
        assert ep.frequency[k] == pytest.approx(cnt / (29 + w))
