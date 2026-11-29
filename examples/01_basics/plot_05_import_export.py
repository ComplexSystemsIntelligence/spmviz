"""
Import and export: pandas, SPMF, networkx, Gephi, Cytoscape
===========================================================

Event logs usually arrive as long tables (case, activity, timestamp). They
become a :class:`~spmviz.SequenceDatabase`; results go to pandas tables, SPMF
files, JSON, and every graph to networkx and on to GraphML, GEXF (Gephi, with
positions and colors), Cytoscape JSON or igraph — node attributes included.
"""

import tempfile
from pathlib import Path

import pandas as pd

import spmviz as sv

tmp = Path(tempfile.mkdtemp())

# %%
# From an event table
# -------------------
# [snippet:eventlog]
log = pd.DataFrame({
    "case":     [1, 1, 1, 2, 2, 3, 3, 3],
    "activity": ["login", "search", "buy", "login", "search", "login", "search", "buy"],
    "time":     pd.to_datetime(["2026-01-01 10:00", "2026-01-01 10:02", "2026-01-01 10:09",
                                "2026-01-02 09:00", "2026-01-02 09:01",
                                "2026-01-03 18:00", "2026-01-03 18:05", "2026-01-03 18:06"]),
})
db = sv.SequenceDatabase.from_event_log(log, case="case", activity="activity", timestamp="time")
ps = sv.mine(db, min_support=2)
print(ps.to_frame()[["pattern", "support", "confidence"]])
# [/snippet:eventlog]

# %%
# Files
# -----
# [snippet:files]
sv.io.write_spmf(db, tmp / "db.txt")                 # SPMF input format (text items coded)
ps.write(tmp / "patterns.txt")                       # SPMF output: #SUP and #SID
ps.write(tmp / "patterns.json")
back = sv.io.read_patterns(tmp / "patterns.json", db)
print((tmp / "patterns.txt").read_text())
# [/snippet:files]

# %%
# Graphs
# ------
# [snippet:graphs]
G = ps.to_networkx("extension")                      # a networkx.DiGraph
print(G.nodes["login → search"])
wn = sv.NBVFS("wn").fit(ps)
for ext in ("gexf", "graphml", "cyjs", "json"):
    wn.write(tmp / f"network.{ext}")                 # with x, y, support, confidence, ...
H = sv.io.read_graph(tmp / "network.graphml")
print(sorted(H.nodes(data=True))[0])
# [/snippet:graphs]
