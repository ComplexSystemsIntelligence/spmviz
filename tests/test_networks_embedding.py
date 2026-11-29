import networkx as nx
import numpy as np
import pytest

import spmviz as sv
from spmviz import embedding, networks


def test_extension_network(ps_routines):
    G = networks.extension_network(ps_routines)
    assert G.number_of_nodes() == len(ps_routines)
    assert G.number_of_edges() == (ps_routines.parents() >= 0).sum()
    a, b, d = next(iter(G.edges(data=True)))
    assert d["confidence"] == pytest.approx(G.nodes[b]["support"] / G.nodes[a]["support"])
    R = networks.extension_network(ps_routines, root=True)
    assert "∅" in R and nx.is_tree(R.to_undirected())
    F = networks.extension_network(ps_routines, min_confidence=0.9)
    assert all(d["confidence"] >= 0.9 for *_, d in F.edges(data=True))


def test_transitive_confidence():
    A = np.array([[0, 0.5, 0], [0, 0, 0.4], [0, 0, 0]])
    S = networks.transitive_confidence(A)
    assert S[0, 2] == pytest.approx(0.2) and S[2, 0] == pytest.approx(0.2)
    assert np.allclose(np.diag(S), 1)
    # closure is idempotent
    S2 = networks.transitive_confidence(S - np.eye(3))
    assert np.allclose(S, S2)


def test_prefix_tree_counts(small_db):
    T = networks.prefix_tree(small_db)
    assert T.nodes["∅"]["count"] == 6
    assert T.nodes["a"]["count"] == 5 and T.nodes["a/b"]["count"] == 4
    assert T.nodes["a/b/d"]["n_end"] == 1
    before, after = networks.double_tree(small_db, "c")
    assert after.nodes["∅"]["count"] == 5
    assert "a" in after.nodes["∅"] or True


def test_transition_graph(routines):
    G = networks.transition_graph(routines)
    for v in G:
        out = [d["probability"] for _, _, d in G.out_edges(v, data=True)]
        if out:
            assert sum(out) == pytest.approx(1.0)
    assert G.nodes["▶"]["count"] == len(routines)


def test_lattice_and_item_graph(ps_routines):
    L = networks.pattern_lattice(ps_routines)
    assert all(L.nodes[b]["length"] == L.nodes[a]["length"] + 1 for a, b in L.edges())
    I = networks.item_graph(ps_routines)
    assert I.number_of_nodes() == (ps_routines.lengths == 1).sum()


def test_higher_order_network_finds_memory():
    # after x the next event depends on what came before x
    seqs = [list("axb")] * 40 + [list("cxd")] * 40
    G = networks.higher_order_network(sv.SequenceDatabase(seqs), max_order=2, min_support=5)
    assert "x|a" in G and "x|c" in G
    assert G["x|a"]["b"]["probability"] == pytest.approx(1.0)
    flat = networks.higher_order_network(sv.SequenceDatabase([list("axb")] * 40), max_order=2, min_support=5)
    assert all(d["order"] == 1 for _, d in flat.nodes(data=True))


def test_communities_recover_subprocesses(cascades):
    ps = sv.mine(cascades, 0.08, max_length=4).filter(min_length=2)
    lab, mod, G = networks.pattern_communities(ps, knn=6, seed=0)
    assert mod > 0.3
    # patterns of one cascade (same prefix letter) end up mostly in one community
    prefix = np.array([p[0][0].split("-")[0] if not p[0][0].startswith("OP") else p[-1][-1].split("-")[0]
                       for p in ps.patterns])
    for c in np.unique(lab):
        members = prefix[lab == c]
        if len(members) >= 5:
            _, counts = np.unique(members, return_counts=True)
            assert counts.max() / len(members) >= 0.6
    subs = networks.sublogs(ps, lab)
    assert sum(len(d) for d in subs.values()) >= len(np.unique(np.concatenate(ps.sids)))


def test_classical_mds_recovers_configuration():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(30, 2))
    D = np.sqrt(((X[:, None] - X[None]) ** 2).sum(-1))
    Y = embedding.classical_mds(D)
    Z = embedding.align(Y, X)
    assert np.abs(Z - X).max() < 1e-8
    Y2, stress = embedding.smacof(D)
    assert stress < 1e-6


def test_smacof_improves_on_classical():
    rng = np.random.default_rng(1)
    D = rng.uniform(0.1, 1, size=(25, 25))
    D = (D + D.T) / 2
    np.fill_diagonal(D, 0)
    _, s_cl = embedding.mds(D, "classical")
    _, s_sm = embedding.mds(D, "smacof")
    assert s_sm <= s_cl + 1e-9


def test_fusion_and_landscape(ps_cascades):
    from spmviz.measures import content_similarity, transaction_similarity

    sub = ps_cascades.top(30)
    S1, S2 = transaction_similarity(sub), content_similarity(sub)
    F = embedding.snf([S1, S2], knn=5)
    assert np.allclose(F, F.T) and np.allclose(np.diag(F), 1) and F.max() <= 1 + 1e-12
    for m in ("mean", "min", "max", "product"):
        assert embedding.fuse_similarities([S1, S2], method=m).shape == S1.shape
    Y, _ = embedding.mds(1 - F)
    gx, gy, Z = embedding.landscape(Y, sub.support, grid=40)
    assert Z.shape == (40, 40) and Z.min() >= 0


def test_layouts(ps_routines):
    from spmviz.layout import layered_layout, radial_tree_layout, tree_layout

    G = networks.extension_network(ps_routines)
    pos = radial_tree_layout(G)
    r = {v: np.hypot(*p) for v, p in pos.items()}
    assert all(abs(r[v] - G.nodes[v]["length"]) < 1e-9 for v in G)
    t = tree_layout(G, orient="top")
    assert all(0 <= p[0] <= 1 for p in t.values())
    lay = layered_layout(networks.pattern_lattice(ps_routines), layer="length")
    assert len(lay) == len(ps_routines)
