
import pytest

import spmviz as sv
from spmviz import backends
from spmviz import datasets as D


def test_bundled():
    assert len(D.load_prefixspan_example()) == 4
    a = D.load_alarm_log()
    assert len(a) == 3956 and a.has_times and a.label(300) == "A300" and a.label(1198) == "O1198"
    assert len(D.load_alarm_log(as_frame=True)) == 28536
    c = D.load_clickstream()
    assert len(c) == 343 and c.n_items == 14 and c.label(0) == "Your last employer"
    assert len(D.load_clickstream(codes=False)) == 343
    m = D.load_melodies()
    assert "song" in m.attributes and len(D.load_melodies("song")) == 13
    ch = D.load_chess_openings(300, random_state=1)
    assert len(ch) == 300 and set(ch.attributes["family"]) <= {"open game", "Sicilian", "semi-open", "closed", "Indian", "flank"}
    assert all(len(s) >= 4 for s in ch)


def test_generators_deterministic():
    for f in (D.make_daily_routines, D.make_customer_journeys, D.make_alarm_cascades, D.make_planted_patterns, D.make_quest):
        a, b = f(50, random_state=5), f(50, random_state=5)
        assert a.sequences == b.sequences
    q = D.make_quest(100, random_state=0)
    assert not q.is_simple
    pl = D.make_planted_patterns(300, random_state=0)
    ps = sv.mine(pl, 0.2, max_length=3)
    assert "X1 → X2 → X3" in ps.labels()


def test_fetch_from_cache(tmp_path):
    assert "SIGN" in D.benchmark_table()["name"].tolist()
    with pytest.raises(FileNotFoundError):
        D.fetch_spmf("SIGN", data_home=tmp_path, download=False)
    (tmp_path / "SIGN.txt").write_text("1 -1 2 -1 -2\n2 -1 -2\n")
    db = D.fetch_spmf("sign", data_home=tmp_path, download=False)
    assert len(db) == 2
    with pytest.raises(KeyError):
        D.fetch_spmf("nope", data_home=tmp_path)


def test_spmf_command_and_output_parsing(tmp_path):
    cmd = backends.spmf_command("spmf.jar", "CM-SPAM", "in.txt", "out.txt", 0.01, 10, 1, 2)
    assert cmd[:5] == ["java", "-jar", "spmf.jar", "run", "CM-SPAM"] and cmd[7] == "1%" and cmd[-2:] == ["2", "true"]
    assert backends.spmf_command("j", "PrefixSpan", "i", "o", 0.5, 4)[-3:] == ["1", "4", "true"]
    with pytest.raises(ValueError):
        backends.spmf_command("j", "BIDE+", "i", "o", 0.5)
    out = tmp_path / "out.txt"
    out.write_text("1 -1 #SUP: 3 #SID: 0 1 2\n1 -1 2 -1 #SUP: 2 #SID: 0 2\n")
    ps = sv.io.read_patterns(out)
    assert ps.patterns == [((1,),), ((1,), (2,))] and list(ps.support) == [3, 2]
    assert ps.sids[1].tolist() == [0, 2]
    with pytest.raises(FileNotFoundError):
        sv.mine(sv.SequenceDatabase(["ab"]), 1, algorithm="spmf", jar=str(tmp_path / "missing.jar"))


@pytest.mark.parametrize("backend,module", [("prefixspan-py", "prefixspan"), ("seq2pat", "sequential.seq2pat"),
                                            ("gsppy", "gsppy.gsp")])
def test_external_backends_agree(backend, module):
    pytest.importorskip(module)
    db = D.make_customer_journeys(150, random_state=4)
    ref = sv.mine(db, 0.1, max_length=4)
    got = sv.mine(db, 0.1, algorithm=backend, max_length=4)
    g, r = dict(zip(got.patterns, got.support)), dict(zip(ref.patterns, ref.support))
    if backend == "gsppy":  # GSP-Py misses some patterns that repeat an item; supports agree
        assert set(g) <= set(r) and all(g[p] == r[p] for p in g)
        assert all(len(set(sv.data.pattern_items(p))) < sv.pattern_length(p) for p in set(r) - set(g))
    else:
        assert g == r
    assert got.params["algorithm"] == backend


def test_available():
    av = backends.available()
    assert set(av) == {"prefixspan-py", "seq2pat", "gsppy", "spmf"}
