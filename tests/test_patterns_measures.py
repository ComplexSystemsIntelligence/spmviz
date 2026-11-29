import numpy as np
import pytest

import spmviz as sv
from spmviz import measures


def test_patternset_structure(small_db):
    ps = sv.mine(small_db, 2)
    k = ps.index_of("a b c")
    assert ps.patterns[ps.parent(k)] == sv.as_pattern("a b")
    assert all(ps.parent(c) == k for c in ps.children(k))
    assert ps.support_of("a b c") == 3
    assert ps.confidence()[k] == pytest.approx(3 / ps.support_of("a b"))
    assert ps.cum_confidence()[k] == pytest.approx(3 / ps.support_of("a"))
    assert len(ps.roots()) == 4  # e occurs once
    assert "a b" in ps and "e e" not in ps
    df = ps.to_frame()
    assert {"pattern", "support", "rel_support", "confidence", "cum_confidence", "parent"} <= set(df.columns)
    T = ps.incidence(sparse=False)
    assert T.shape == (len(ps), 6) and (T.sum(1) == ps.support).all()


def test_patternset_selection(small_db):
    ps = sv.mine(small_db, 2)
    assert set(ps.filter(starts_with="b").start_items()) == {"b"}
    assert set(ps.filter(ends_with="d").last_items()) == {"d"}
    assert all(sv.is_subpattern(sv.as_pattern("a c"), p) for p in ps.filter(contains="a c").patterns)
    assert (ps.filter(min_length=2, max_length=2).lengths == 2).all()
    assert (ps.filter(min_support=0.6).support >= 4).all()
    s = ps.sort("support")
    assert (np.diff(s.support) <= 0).all()
    assert len(ps.top(3)) == 3
    assert len(ps[ps.lengths == 1]) == 4
    gapped = sv.mine(small_db, 2, max_gap=1)
    closed = gapped.filter(min_length=3).prefix_closure()
    assert all(closed.parent(k) >= 0 for k in range(len(closed)) if closed.lengths[k] > 1)


def test_measures_table(ps_routines):
    df = ps_routines.measures(continuation_entropy=True, timing=True)
    assert {"lift", "leverage", "n_children", "entropy", "mean_span", "mean_gap"} <= set(df.columns)
    assert np.isnan(df.loc[df["length"] == 1, "lift"]).all()
    assert (df["entropy"] >= 0).all()


def test_continuation():
    db = sv.SequenceDatabase(["abc", "abd", "ab", "acd"])
    d = measures.continuation(db, "a b")
    assert d.to_dict() == pytest.approx({"c": 1 / 3, "d": 1 / 3, "$": 1 / 3})
    assert measures.continuation_entropy(db, "a b") == pytest.approx(np.log2(3))
    c = measures.continuation(db, "a", normalize=False, occurrence="all")
    assert c.sum() == 4
    assert measures.entropy([0.5, 0.5]) == pytest.approx(1.0)


def test_contrast():
    db = sv.datasets.make_customer_journeys(600, random_state=1)
    ps = sv.mine(db, 0.05, max_gap=1, max_length=4)
    df = measures.contrast(ps, "device", positive="desktop")
    assert {"supp[desktop]", "supp[mobile]", "log2_ratio", "p_value", "growth_rate"} <= set(df.columns)
    row = df[df["pattern"] == "payment → confirmation"].iloc[0]
    assert row["supp[desktop]"] > row["supp[mobile]"]


def test_similarities(ps_cascades):
    J = measures.transaction_similarity(ps_cascades)
    assert np.allclose(J, J.T) and np.allclose(np.diag(J), 1) and J.min() >= 0
    for m in ("dice", "overlap", "cosine"):
        S = measures.transaction_similarity(ps_cascades, m)
        assert np.allclose(S, S.T)
    sub = ps_cascades.top(20)
    for m in ("lcs", "edit", "items"):
        C = measures.content_similarity(sub, m)
        assert np.allclose(C, C.T) and C.max() <= 1 + 1e-12
    with pytest.raises(ValueError):
        measures.transaction_similarity(ps_cascades, "nope")


def test_pattern_counts(routines):
    t = measures.pattern_counts(routines, [0.6, 0.4], max_gap=2, max_length=5)
    assert (t["all"] >= t["closed"]).all() and (t["closed"] >= t["maximal"]).all()
    assert t["all"].iloc[1] >= t["all"].iloc[0]
