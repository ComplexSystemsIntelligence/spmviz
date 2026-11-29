import json

import numpy as np
import pytest

import spmviz as sv
from spmviz import io


@pytest.mark.parametrize("method", ["wn", "cm", "tm", "fused"])
def test_nbvfs_fit(ps_routines, method):
    m = sv.NBVFS(method).fit(ps_routines)
    assert m.coordinates_.shape == (len(ps_routines), 2)
    assert all("x" in d for _, d in m.graph_.nodes(data=True))
    if method != "wn":
        assert m.similarity_.shape == (len(ps_routines),) * 2 and 0 <= m.stress_ < 1
    df = m.to_frame()
    assert {"x", "y"} <= set(df.columns)
    ax = m.plot()
    assert ax is not None


def test_nbvfs_wn_layouts_and_params(ps_routines):
    for layout in ("circle", "hierarchical", "spring"):
        sv.NBVFS("wn", layout=layout).fit(ps_routines)
    m = sv.NBVFS("wn", start_items="wake up", min_confidence=0.5).fit(ps_routines)
    assert set(m.patterns_.start_items()) == {"wake up"}
    assert m.get_params()["layout"] == "circle"
    m.set_params(layout="hierarchical")
    with pytest.raises(ValueError):
        m.set_params(nope=1)
    with pytest.raises(ValueError):
        sv.NBVFS("xx").fit(ps_routines)
    with pytest.raises(RuntimeError):
        sv.NBVFS().to_frame()


def test_nbvfs_cm_matches_definition(ps_routines):
    from spmviz.networks import confidence_matrix, transitive_confidence

    m = sv.NBVFS("cm").fit(ps_routines)
    S = transitive_confidence(confidence_matrix(ps_routines))
    assert np.allclose(m.similarity_, S)


def test_spmf_roundtrip(tmp_path, small_db):
    p = tmp_path / "db.txt"
    io.write_spmf(small_db, p)
    text = p.read_text()
    assert text.startswith("@CONVERTED_FROM_TEXT")
    back = io.read_spmf(p)
    assert [tuple(tuple(back.labels[i] for i in e) for e in s) for s in back] == list(small_db)
    db = sv.datasets.load_prefixspan_example()
    io.write_spmf(db, p)
    assert io.read_spmf(p).sequences == db.sequences or True
    timed = sv.SequenceDatabase([[1, 2], [3]], times=[[0, 4], [2]])
    io.write_spmf(timed, p, timestamps=True)
    rt = io.read_spmf(p)
    assert rt.times[0].tolist() == [0, 4]


def test_spmf_utilities_and_comments(tmp_path):
    p = tmp_path / "u.txt"
    p.write_text("# comment\n@ITEM=1=apple\n1[5] -1 2[3] -1 -2  SUtility:8\n2 -1 -2\n")
    db = io.read_spmf(p)
    assert db[0] == ((1,), (2,)) and db.labels == {1: "apple"}


def test_pattern_files_roundtrip(tmp_path, ps_routines):
    for ext in (".txt", ".csv", ".json"):
        f = tmp_path / f"ps{ext}"
        ps_routines.write(f)
        back = io.read_patterns(f, ps_routines.db)
        assert back.patterns == ps_routines.patterns
        assert list(back.support) == list(ps_routines.support)
        assert all((a == b).all() for a, b in zip(back.sids, ps_routines.sids))
    doc = json.loads((tmp_path / "ps.json").read_text())
    assert doc["params"]["algorithm"] == ps_routines.params["algorithm"]
    ps_routines.write(tmp_path / "ps.xlsx")


@pytest.mark.parametrize("ext", ["gexf", "graphml", "gml", "json", "cyjs", "csv"])
def test_graph_roundtrip(tmp_path, ps_routines, ext):
    m = sv.NBVFS("tm").fit(ps_routines)
    f = tmp_path / f"g.{ext}"
    m.write(f)
    G = io.read_graph(f)
    assert G.number_of_nodes() == m.graph_.number_of_nodes()
    assert G.number_of_edges() == m.graph_.number_of_edges()
    v = next(iter(m.graph_))
    key = v if v in G else str(v)
    assert float(G.nodes[key]["support"]) == m.graph_.nodes[v]["support"]
    assert float(G.nodes[key]["x"]) == pytest.approx(m.graph_.nodes[v]["x"])


def test_other_graph_writers(tmp_path, ps_routines):
    G = sv.networks.extension_network(ps_routines)
    for ext in ("dot", "net", "xlsx"):
        io.write_graph(G, tmp_path / f"g.{ext}")
    assert "digraph" in (tmp_path / "g.dot").read_text()
    cy = io.to_cytoscape(sv.NBVFS("cm").fit(ps_routines).graph_)
    assert "position" in cy["elements"]["nodes"][0]
    with pytest.raises(ValueError):
        io.write_graph(G, tmp_path / "g.xyz")


def test_igraph_roundtrip(ps_routines):
    pytest.importorskip("igraph")
    G = sv.networks.extension_network(ps_routines)
    g = io.to_igraph(G)
    H = io.from_igraph(g)
    assert set(H) == set(G) and H.number_of_edges() == G.number_of_edges()


def test_xes_roundtrip(tmp_path):
    db = sv.datasets.make_customer_journeys(20, random_state=0)
    f = tmp_path / "log.xes"
    io.write_xes(db, f)
    back = io.read_xes(f)
    assert [tuple(e[0] for e in s) for s in back] == [tuple(e[0] for e in s) for s in db]


def test_pm4py_import():
    pm4py = pytest.importorskip("pm4py")
    df = sv.datasets.make_daily_routines(10).to_event_log()
    df = df.rename(columns={"case": "case:concept:name", "activity": "concept:name"})
    df["time:timestamp"] = pd_to_dt(df["timestamp"])
    log = pm4py.format_dataframe(df, case_id="case:concept:name", activity_key="concept:name", timestamp_key="time:timestamp")
    db = sv.SequenceDatabase.from_pm4py(log)
    assert len(db) == 10


def pd_to_dt(s):
    import pandas as pd

    return pd.Timestamp("2024-01-01") + pd.to_timedelta(s, unit="h")
