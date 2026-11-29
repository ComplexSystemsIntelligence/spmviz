import numpy as np
import pandas as pd
import pytest

import spmviz as sv
from spmviz.data import (
    Constraints,
    as_pattern,
    contains,
    find_occurrence,
    format_pattern,
    is_subpattern,
    parent_pattern,
)


def test_as_pattern_forms():
    assert as_pattern("a (c b) d") == (("a",), ("b", "c"), ("d",))
    assert as_pattern("a -> b → c") == (("a",), ("b",), ("c",))
    assert as_pattern("<a (bc)>") == (("a",), ("bc",))
    assert as_pattern("1 -1 2 3 -1 -2") == ((1,), (2, 3))
    assert as_pattern(["x", ["z", "y"]]) == (("x",), ("y", "z"))
    assert as_pattern(5) == ((5,),)
    assert as_pattern("1 2", {"1": 1, "2": 2}) == ((1,), (2,))


def test_format_styles():
    p = (("a",), ("b", "c"))
    assert format_pattern(p) == "a → (b, c)"
    assert format_pattern(p, "ascii") == "a -> (b,c)"
    assert format_pattern(p, "angle") == "⟨a (bc)⟩"
    assert format_pattern(((10,), (20, 30)), "angle") == "⟨10 (20 30)⟩"
    assert format_pattern(p, "compact") == "a (b c)"
    assert format_pattern(((1,), (2, 3)), "spmf") == "1 -1 2 3 -1"
    assert format_pattern(p, "underscore") == "a_(b,c)"
    assert format_pattern(p, labels={"a": "A"}) == "A → (b, c)"
    with pytest.raises(ValueError):
        format_pattern(p, "nope")


def test_parent_and_subpattern():
    assert parent_pattern((("a",), ("b", "c"))) == (("a",), ("b",))
    assert parent_pattern((("a",), ("b",))) == (("a",),)
    assert parent_pattern((("a",),)) == ()
    assert is_subpattern(as_pattern("a c"), as_pattern("a b c"))
    assert not is_subpattern(as_pattern("c a"), as_pattern("a b c"))
    assert is_subpattern(as_pattern("(a b)"), as_pattern("x (a b c)"))


def test_containment_and_gaps():
    s = ["a", "b", "x", "c"]
    assert find_occurrence(s, "a c") == [0, 3]
    assert find_occurrence(s, "a c", max_gap=2) is None
    assert find_occurrence(s, "b c", max_gap=2) == [1, 3]
    assert find_occurrence(s, "a b", min_gap=2) is None
    assert find_occurrence(s, "a c", max_span=2) is None
    assert contains(["a", ("b", "c"), "d"], "a (b c)")
    assert not contains(["a", "b", "c"], "a c", max_gap=1)
    # earliest end, latest start
    assert find_occurrence(list("aab"), "a b", max_gap=1) == [1, 2]


def test_time_constraints():
    s, t = ["a", "b", "c"], [0.0, 5.0, 6.0]
    assert find_occurrence(s, "a b", times=t, gap_unit="time", max_gap=4) is None
    assert find_occurrence(s, "b c", times=t, gap_unit="time", max_gap=4) == [1, 2]
    with pytest.raises(ValueError):
        find_occurrence(s, "a b", gap_unit="time", max_gap=3)
    with pytest.raises(ValueError):
        Constraints(gap_unit="days")


def test_database_basics(small_db):
    db = small_db
    assert db.n_sequences == 6 and db.n_items == 5
    assert db.alphabet == list("abcde")
    assert db.is_simple
    assert db.support("a b c") == 3
    assert db.contains("a b").sum() == 4
    st = db.stats()
    assert st["max_length"] == 5 and st["min_length"] == 3
    assert db.item_support()["a"] == 5
    assert db.item_frequency()["a"] == 6
    assert len(db[[0, 2]]) == 2 and db[1] == tuple((c,) for c in "abce")
    assert len(db.filter(min_length=5)) == 1
    assert len(db.filter(contains="a e")) == 1
    assert "SequenceDatabase" in repr(db)


def test_event_log_and_grouping():
    log = pd.DataFrame({"case": [1, 1, 1, 2, 2], "activity": ["a", "b", "c", "a", "c"],
                        "t": [0, 5, 5, 1, 0], "g": ["x", "x", "x", "y", "y"]})
    db = sv.SequenceDatabase.from_event_log(log, timestamp="t", attributes=["g"])
    assert db[1] == (("c",), ("a",))  # sorted by time
    assert db.times[0].tolist() == [0, 5, 5]
    db2 = sv.SequenceDatabase.from_event_log(log, timestamp="t", group_simultaneous=True)
    assert db2[0] == (("a",), ("b", "c"))
    db3 = sv.SequenceDatabase.from_event_log(log, timestamp="t", sort=False)
    assert db3[1] == (("a",), ("c",))
    assert db.attributes["g"].tolist() == ["x", "y"]
    assert set(db.split("g")) == {"x", "y"}
    back = db.to_event_log()
    assert list(back.columns) == ["case", "activity", "timestamp", "position"] and len(back) == 5


def test_datetime_timestamps():
    log = pd.DataFrame({"case": [1, 1], "activity": ["a", "b"],
                        "t": pd.to_datetime(["2024-01-01 10:00", "2024-01-01 10:01"])})
    db = sv.SequenceDatabase.from_event_log(log, timestamp="t")
    assert db.time_is_datetime and np.diff(db.times[0])[0] == 60.0


def test_other_constructors():
    db = sv.SequenceDatabase.from_strings(["wake shower coffee", "wake coffee"], sep=" ")
    assert db.support("wake coffee") == 2
    wide = pd.DataFrame({"t1": ["a", "a"], "t2": ["a", "b"], "t3": ["b", np.nan]})
    assert sv.SequenceDatabase.from_wide(wide, collapse=True)[0] == (("a",), ("b",))
    assert len(sv.SequenceDatabase.from_wide(wide)[1]) == 2
    m = sv.SequenceDatabase(["ab"]).map_items({"a": "A"})
    assert m.alphabet == ["A", "b"]
    assert len(sv.SequenceDatabase(["abc", "bcd", "cde"]).sample(2, random_state=0)) == 2
    with pytest.raises(ValueError):
        sv.SequenceDatabase(["ab"], times=[[0]])
