import matplotlib.pyplot as plt
import pytest

import spmviz as sv
from spmviz import viz


def test_mdl_summary_finds_planted_runs():
    seqs = [["x", "y", "z", "w"] + list("ab")] * 30 + [list("abab")] * 10 + [["q", "x", "y", "z", "w"]] * 10
    db = sv.SequenceDatabase(seqs)
    s = sv.mdl_summary(db, min_support=0.1, max_length=6)
    assert s.compression < 0.7
    assert any("x → y → z → w" in lab for lab in s.patterns.labels())
    assert all(u > 0 for u in s.usage.values())
    assert len(s.covers) == len(db)
    assert {"pattern", "usage"} <= set(s.to_frame().columns)


def test_predict_next():
    db = sv.SequenceDatabase([list("abc")] * 8 + [list("abd")] * 2 + [list("xbe")] * 5)
    ps = sv.mine(db, 2, max_gap=1)
    pred = sv.predict_next(ps, "a b", k=3)
    assert pred.iloc[0]["next"] == "c" and pred.iloc[0]["probability"] == pytest.approx(0.8)
    emp = sv.predict_next(db, "x b")
    assert emp.iloc[0]["next"] == "e"
    assert sv.predict_next(ps, "q").empty


PLOTS = {
    "nbvfs_wn": lambda ps, db: viz.plot_nbvfs_wn(ps),
    "nbvfs_cm": lambda ps, db: viz.plot_nbvfs_cm(ps, start_items="wake up"),
    "nbvfs_tm": lambda ps, db: viz.plot_nbvfs_tm(ps, labels=5),
    "patterns": lambda ps, db: viz.plot_patterns(ps, top=8),
    "prediction": lambda ps, db: viz.plot_prediction(ps, "wake up coffee"),
    "prefix_tree": lambda ps, db: viz.plot_prefix_tree(db, max_depth=3),
    "pattern_tree": lambda ps, db: viz.plot_prefix_tree(ps, max_depth=3),
    "entropy_tree": lambda ps, db: viz.plot_prefix_tree(db, max_depth=3, color_by="entropy"),
    "contrast": lambda ps, db: viz.plot_sunburst(db, max_depth=3, color_by="contrast", groups="persona"),
    "sunburst": lambda ps, db: viz.plot_sunburst(db, max_depth=3),
    "icicle": lambda ps, db: viz.plot_icicle(db, max_depth=3, time_aware=True),
    "double_tree": lambda ps, db: viz.plot_double_tree(db, "work", max_depth=2),
    "sankey": lambda ps, db: viz.plot_sankey(db, max_steps=4),
    "growth": lambda ps, db: viz.plot_growth_sankey(ps, max_length=3),
    "dfg": lambda ps, db: viz.plot_transition_graph(db, top_edges=20),
    "dfg_spring": lambda ps, db: viz.plot_transition_graph(db, layout="spring", labels="probability"),
    "chord": lambda ps, db: viz.plot_chord(db, top=6),
    "matrixwave": lambda ps, db: viz.plot_matrixwave(db, steps=2),
    "hon": lambda ps, db: viz.plot_hon(db, min_support=10),
    "tmatrix": lambda ps, db: viz.plot_transition_matrix(db, normalize=None),
    "incidence": lambda ps, db: viz.plot_incidence(ps, top=20),
    "simmat": lambda ps, db: viz.plot_similarity_matrix(ps, "content", top=15),
    "rules": lambda ps, db: viz.plot_rules_matrix(ps),
    "scatter": lambda ps, db: viz.plot_pattern_scatter(ps, "support", "lift", color_by="start"),
    "embedding": lambda ps, db: viz.plot_embedding(ps, "confidence", color_by="length"),
    "communities": lambda ps, db: viz.plot_communities(ps, knn=4),
    "landscape": lambda ps, db: viz.plot_landscape(ps),
    "lattice": lambda ps, db: viz.plot_lattice(ps, highlight="maximal"),
    "upset": lambda ps, db: viz.plot_upset(ps, top=5),
    "explosion": lambda ps, db: viz.plot_explosion(sv.measures.pattern_counts(db, [0.6, 0.5], max_gap=2, max_length=4)),
    "index": lambda ps, db: viz.plot_sequence_index(db, highlight="wake up coffee", sort="pattern"),
    "chronogram": lambda ps, db: viz.plot_state_distribution(db, include_end=True),
    "seqfreq": lambda ps, db: viz.plot_sequence_frequency(db),
    "dotted": lambda ps, db: viz.plot_dotted_chart(db, highlight="wake up coffee", relative=False),
    "logo": lambda ps, db: viz.plot_sequence_logo(db, anchor="lunch", info=False),
    "cover": lambda ps, db: viz.plot_cover(db, sv.mdl_summary(db, min_support=0.2)),
    "gaps": lambda ps, db: viz.plot_gap_distribution(ps, which="gap"),
    "arc": lambda ps, db: viz.plot_arc_diagram([e[0] for s in db[:3] for e in s]),
    "episodes": lambda ps, db: viz.plot_episode_timeline(sv.mine_episodes([e[0] for s in db[:20] for e in s],
                                                                              window=4, min_frequency=0.05)),
    "overview": lambda ps, db: viz.plot_overview(ps),
}


@pytest.mark.parametrize("name", sorted(PLOTS))
def test_plot_smoke(name, ps_routines, routines):
    out = PLOTS[name](ps_routines, routines)
    fig = out if hasattr(out, "savefig") else out.figure
    assert len(fig.axes) >= 1
    plt.close("all")


def test_interactive(ps_routines, routines, tmp_path):
    pytest.importorskip("plotly")
    from spmviz import interactive

    for f in (interactive.sunburst_figure, interactive.icicle_figure, interactive.treemap_figure, interactive.sankey_figure):
        assert f(routines).data
    assert interactive.nbvfs_figure(sv.NBVFS("cm").fit(ps_routines)).data
    assert interactive.embedding_figure(ps_routines).data
    sv.NBVFS("tm").fit(ps_routines).to_html(tmp_path / "tm.html")
    assert (tmp_path / "tm.html").exists()
    pytest.importorskip("pyvis")
    net = sv.NBVFS("wn").fit(ps_routines).to_html(tmp_path / "wn.html", engine="pyvis")
    assert len(net.nodes) == len(ps_routines)
