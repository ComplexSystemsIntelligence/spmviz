"""Import and export of sequence databases, pattern sets and graphs.

=================  ===========================================================
object             formats
=================  ===========================================================
SequenceDatabase   SPMF (``-1``/``-2``, ``@ITEM`` labels, ``<t>`` timestamps,
                   utilities ignored), CSV event logs, XES, pandas, pm4py
PatternSet         SPMF output (``#SUP``, ``#SID``), CSV, JSON, Excel
graphs             GEXF (Gephi, with positions, colors, sizes), GraphML, GML,
                   node-link JSON, Cytoscape JSON (with positions), Graphviz DOT,
                   Pajek, CSV/Excel node and edge tables, igraph
=================  ===========================================================
"""

from __future__ import annotations

import json
import pathlib
import re
import xml.etree.ElementTree as ET

import matplotlib.colors as mcolors
import networkx as nx
import numpy as np
import pandas as pd

from .data import SequenceDatabase, as_pattern, format_pattern, item_key
from .patterns import PatternSet

__all__ = [
    "from_igraph",
    "read_graph",
    "read_patterns",
    "read_spmf",
    "read_xes",
    "to_cytoscape",
    "to_igraph",
    "write_graph",
    "write_patterns",
    "write_spmf",
    "write_xes",
]

_UTIL = re.compile(r"\[[^\]]*\]$")


# ---------------------------------------------------------------------------
# sequence databases
# ---------------------------------------------------------------------------
def read_spmf(path, name: str | None = None) -> SequenceDatabase:
    """Read a sequence database in SPMF format.

    Items are integers separated by spaces, ``-1`` closes an itemset, ``-2`` a
    sequence. Supported extensions: ``@ITEM=<code>=<label>`` lines (labels),
    ``<t>`` timestamps before an itemset, ``item[utility]`` annotations and a
    trailing ``SUtility:`` field (dropped), comment lines (``#``, ``%``, ``@``).

    Examples
    --------
    >>> import io, tempfile, pathlib
    >>> p = pathlib.Path(tempfile.mkdtemp()) / "db.txt"
    >>> _ = p.write_text("1 -1 1 2 3 -1 -2\\n2 -1 3 -1 -2\\n")
    >>> read_spmf(p)[0]
    ((1,), (1, 2, 3))
    """
    labels: dict = {}
    seqs, times = [], []
    timed = False
    for raw in pathlib.Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("@ITEM="):
            _, code, lab = line.split("=", 2)
            try:
                labels[int(code)] = lab
            except ValueError:
                pass
            continue
        if line[0] in "#%@":
            continue
        if "SUtility:" in line:
            line = line.split("SUtility:")[0]
        seq, tt, cur, t_cur = [], [], [], None
        for tok in line.split():
            if tok.startswith("<") and tok.endswith(">"):
                timed = True
                t_cur = float(tok[1:-1])
                continue
            tok = _UTIL.sub("", tok)
            if tok == "-1":
                if cur:
                    seq.append(tuple(cur))
                    tt.append(t_cur if t_cur is not None else len(tt))
                cur = []
            elif tok == "-2":
                break
            else:
                try:
                    cur.append(int(tok))
                except ValueError:
                    cur.append(tok)
        if cur:
            seq.append(tuple(cur))
            tt.append(t_cur if t_cur is not None else len(tt))
        seqs.append(seq)
        times.append(tt)
    return SequenceDatabase(seqs, times=times if timed else None, labels=labels or None, name=name)


def write_spmf(db: SequenceDatabase, path, timestamps: bool = False) -> None:
    """Write a database in SPMF format.

    Non-integer items are coded 1, 2, ... and written as ``@CONVERTED_FROM_TEXT``
    with ``@ITEM`` lines, which SPMF reads back with the original names.
    """
    items = db.alphabet
    integer = all(isinstance(i, (int, np.integer)) and not isinstance(i, bool) and i >= 0 for i in items)
    code = {i: i for i in items} if integer else {i: k + 1 for k, i in enumerate(items)}
    lines = []
    if not integer:
        lines.append("@CONVERTED_FROM_TEXT")
        lines.extend(f"@ITEM={code[i]}={db.label(i)}" for i in items)
    elif db.labels:
        lines.extend(f"@ITEM={i}={db.labels[i]}" for i in items if i in db.labels)
    for k, s in enumerate(db):
        parts = []
        for j, e in enumerate(s):
            if timestamps and db.times is not None:
                parts.append(f"<{db.times[k][j]:g}>")
            parts.append(" ".join(str(code[i]) for i in e) + " -1")
        lines.append(" ".join(parts) + " -2")
    pathlib.Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_xes(path, case_key: str = "concept:name", activity_key: str = "concept:name",
             timestamp_key: str = "time:timestamp") -> SequenceDatabase:
    """Read an XES event log (IEEE 1849) without external dependencies."""
    tree = ET.parse(str(path))
    root = tree.getroot()

    def local(tag):
        return tag.split("}")[-1]

    rows = []
    for k, tr in enumerate(x for x in root if local(x.tag) == "trace"):
        cid = str(k)
        for a in tr:
            if local(a.tag) != "event" and a.get("key") == case_key:
                cid = a.get("value")
        for ev in (x for x in tr if local(x.tag) == "event"):
            act, ts = None, None
            for a in ev:
                if a.get("key") == activity_key:
                    act = a.get("value")
                elif a.get("key") == timestamp_key:
                    ts = a.get("value")
            rows.append((cid, act, ts))
    df = pd.DataFrame(rows, columns=["case", "activity", "timestamp"])
    has_t = df["timestamp"].notna().all() and len(df)
    if has_t:
        df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, format="ISO8601").dt.tz_localize(None)
    return SequenceDatabase.from_event_log(df, timestamp="timestamp" if has_t else None)


def write_xes(db: SequenceDatabase, path) -> None:
    """Write a database as an XES event log (one trace per sequence, one event per item)."""
    log = ET.Element("log", {"xes.version": "1.0", "xmlns": "http://www.xes-standard.org/"})
    for k, s in enumerate(db):
        tr = ET.SubElement(log, "trace")
        ET.SubElement(tr, "string", {"key": "concept:name", "value": str(db.ids[k])})
        for j, e in enumerate(s):
            for i in e:
                ev = ET.SubElement(tr, "event")
                ET.SubElement(ev, "string", {"key": "concept:name", "value": db.label(i)})
                if db.times is not None:
                    sec = float(db.times[k][j])
                    t = pd.Timestamp(sec, unit="s") if db.time_is_datetime else pd.Timestamp(0) + pd.Timedelta(seconds=sec)
                    ET.SubElement(ev, "date", {"key": "time:timestamp", "value": t.isoformat()})
    ET.ElementTree(log).write(str(path), encoding="utf-8", xml_declaration=True)


# ---------------------------------------------------------------------------
# pattern sets
# ---------------------------------------------------------------------------
def write_patterns(ps: PatternSet, path, sids: bool = True) -> None:
    """Write a pattern set; the format follows the extension.

    ``.txt``/``.spmf``: SPMF output lines ``1 -1 2 -1 #SUP: 5 #SID: 0 3``;
    ``.csv``: table with the SPMF and arrow notations, supports, confidences and sids;
    ``.json``: patterns as nested lists with supports, sids and the run parameters;
    ``.xlsx``: the measure table (needs openpyxl).
    """
    p = pathlib.Path(path)
    ext = p.suffix.lower()
    if ext in (".txt", ".spmf"):
        lines = []
        items = sorted({i for pat in ps.patterns for e in pat for i in e}, key=item_key)
        integer = all(isinstance(i, (int, np.integer)) and not isinstance(i, bool) and i >= 0 for i in items)
        code = {i: i for i in items} if integer else {i: k + 1 for k, i in enumerate(items)}
        if not integer:  # SPMF convention for text items
            lines.append("@CONVERTED_FROM_TEXT")
            lines.extend(f"@ITEM={code[i]}={i}" for i in items)
        for k, pat in enumerate(ps.patterns):
            s = format_pattern(tuple(tuple(code[i] for i in e) for e in pat), "spmf") + f" #SUP: {int(ps.support[k])}"
            if sids and (ps.has_sids or ps.db is not None):
                s += " #SID: " + " ".join(str(int(x)) for x in ps.sids[k])
            lines.append(s)
        p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    elif ext == ".csv":
        df = ps.to_frame()
        df.insert(0, "items", [json.dumps([list(e) for e in q], ensure_ascii=False, default=_py) for q in ps.patterns])
        if sids and (ps.has_sids or ps.db is not None):
            df["sids"] = [" ".join(str(int(x)) for x in s) for s in ps.sids]
        df.to_csv(p, index=False)
    elif ext == ".json":
        doc = {
            "n_sequences": ps.n_sequences,
            "params": _jsonable(ps.params),
            "patterns": [
                {"pattern": [list(e) for e in pat], "label": ps.label(k), "support": int(ps.support[k]),
                 **({"sids": [int(x) for x in ps.sids[k]]} if sids and (ps.has_sids or ps.db is not None) else {})}
                for k, pat in enumerate(ps.patterns)
            ],
        }
        p.write_text(json.dumps(doc, indent=1, ensure_ascii=False, default=_py), encoding="utf-8")
    elif ext == ".xlsx":
        ps.measures().to_excel(p, index=False)
    else:
        raise ValueError(f"unsupported extension {ext!r}")


def _py(x):
    if isinstance(x, np.generic):
        return x.item()
    return str(x)


def _jsonable(d):
    try:
        json.dumps(d, default=_py)
        return json.loads(json.dumps(d, default=_py))
    except TypeError:
        return {k: str(v) for k, v in d.items()}


def read_patterns(path, db: SequenceDatabase | None = None) -> PatternSet:
    """Read a pattern set written by :func:`write_patterns` or by SPMF (``#SUP``/``#SID`` lines)."""
    p = pathlib.Path(path)
    ext = p.suffix.lower()
    n = len(db) if db is not None else None
    if ext == ".json":
        doc = json.loads(p.read_text(encoding="utf-8"))
        pats = [tuple(tuple(e) for e in r["pattern"]) for r in doc["patterns"]]
        sup = [r["support"] for r in doc["patterns"]]
        sids = [r["sids"] for r in doc["patterns"]] if all("sids" in r for r in doc["patterns"]) else None
        return PatternSet(pats, sup, sids, doc.get("n_sequences") or n, db, doc.get("params"))
    if ext == ".csv":
        df = pd.read_csv(p, keep_default_na=False)
        if "items" in df:
            pats = [tuple(tuple(e) for e in json.loads(s)) for s in df["items"]]
        else:
            pats = [as_pattern(s) for s in (df["spmf"] if "spmf" in df else df["pattern"])]
        if db is not None:
            pats = [db.pattern(q) for q in pats]
        sids = [[int(x) for x in str(s).split()] for s in df["sids"]] if "sids" in df else None
        return PatternSet(pats, df["support"].astype(int), sids, n, db, {"source": str(p)})
    # SPMF output
    pats, sup, sids, names = [], [], [], {}
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.startswith("@ITEM="):
            _, c, lab = line.split("=", 2)
            names[int(c)] = lab
            continue
        if "#SUP:" not in line:
            continue
        left, right = line.split("#SUP:", 1)
        q = as_pattern(left.strip())
        if names:
            q = tuple(tuple(names.get(i, i) for i in e) for e in q)
        pats.append(db.pattern(q) if db is not None else q)
        if "#SID:" in right:
            s, ids = right.split("#SID:", 1)
            sup.append(int(s.split()[0]))
            sids.append([int(x) for x in ids.split()])
        else:
            sup.append(int(right.split()[0]))
    return PatternSet(pats, sup, sids if len(sids) == len(pats) else None, n, db, {"source": str(p)})


# ---------------------------------------------------------------------------
# graphs
# ---------------------------------------------------------------------------
def _clean_attrs(G: nx.Graph) -> nx.Graph:
    H = G.copy()
    for _, d in H.nodes(data=True):
        for k in list(d):
            v = d[k]
            if v is None:
                del d[k]
            elif isinstance(v, np.generic):
                d[k] = v.item()
            elif not isinstance(v, (str, int, float, bool)):
                d[k] = str(v)
    for *_, d in H.edges(data=True):
        for k in list(d):
            v = d[k]
            if v is None:
                del d[k]
            elif isinstance(v, np.generic):
                d[k] = v.item()
            elif not isinstance(v, (str, int, float, bool)):
                d[k] = str(v)
    for k in list(H.graph):
        if not isinstance(H.graph[k], (str, int, float, bool)):
            H.graph[k] = str(H.graph[k])
    return H


def write_graph(G: nx.Graph, path, format: str | None = None, scale: float = 400.0) -> None:
    """Write a graph with all node and edge attributes (format from the extension).

    ``.gexf`` also writes Gephi's ``viz`` position (from ``x``, ``y``), color
    (from ``color`` or ``start``/``item`` colors) and size (from ``support``);
    ``.cyjs`` writes Cytoscape JSON with positions; ``.csv`` and ``.xlsx`` write
    node and edge tables (``<name>_nodes.csv``/``<name>_edges.csv`` or two sheets);
    ``.dot`` writes Graphviz.
    """
    p = pathlib.Path(path)
    fmt = (format or p.suffix.lstrip(".")).lower()
    H = _clean_attrs(G)
    if fmt == "gexf":
        sup = np.array([d.get("support", 1) for _, d in H.nodes(data=True)], dtype=float)
        smax = sup.max() if len(sup) else 1
        from .viz._style import item_colors

        keys = [d.get("start", d.get("item", "")) for _, d in H.nodes(data=True)]
        cm = item_colors(list(dict.fromkeys(keys)))
        for (_, d), key in zip(H.nodes(data=True), keys, strict=True):
            viz = {}
            if "x" in d and "y" in d and np.isfinite(d["x"]):
                viz["position"] = {"x": float(d["x"]) * scale, "y": float(d["y"]) * scale, "z": 0.0}
            r, g, b = (int(255 * c) for c in mcolors.to_rgb(d.get("color", cm.get(key, "#285780"))))
            viz["color"] = {"r": r, "g": g, "b": b, "a": 1.0}
            viz["size"] = float(5 + 25 * np.sqrt(d.get("support", 1) / smax)) if smax else 10.0
            d["viz"] = viz
        nx.write_gexf(H, p)
    elif fmt == "graphml":
        nx.write_graphml(H, p)
    elif fmt == "gml":
        nx.write_gml(H, p, stringizer=str)
    elif fmt == "json":
        p.write_text(json.dumps(nx.node_link_data(H, edges="edges"), indent=1, ensure_ascii=False, default=_py), encoding="utf-8")
    elif fmt == "cyjs":
        p.write_text(json.dumps(to_cytoscape(H, scale), indent=1, ensure_ascii=False, default=_py), encoding="utf-8")
    elif fmt == "dot":
        p.write_text(_to_dot(H), encoding="utf-8")
    elif fmt in ("net", "pajek"):
        nx.write_pajek(nx.relabel_nodes(H, {v: str(v) for v in H}), p)
    elif fmt == "csv":
        nodes, edges = _tables(H)
        nodes.to_csv(p.with_name(p.stem + "_nodes.csv"), index=False)
        edges.to_csv(p.with_name(p.stem + "_edges.csv"), index=False)
    elif fmt == "xlsx":
        nodes, edges = _tables(H)
        with pd.ExcelWriter(p) as xw:
            nodes.to_excel(xw, sheet_name="nodes", index=False)
            edges.to_excel(xw, sheet_name="edges", index=False)
    else:
        raise ValueError(f"unsupported graph format {fmt!r}")


def _tables(G):
    nodes = pd.DataFrame([{"id": v, **d} for v, d in G.nodes(data=True)])
    edges = pd.DataFrame([{"source": a, "target": b, **d} for a, b, d in G.edges(data=True)],
                         columns=None if G.number_of_edges() else ["source", "target"])
    return nodes, edges


def _to_dot(G) -> str:
    def q(s):
        return '"' + str(s).replace('"', '\\"') + '"'

    kind, arrow = ("digraph", "->") if G.is_directed() else ("graph", "--")
    out = [f"{kind} spmviz {{", "  node [shape=box, style=rounded];"]
    for v, d in G.nodes(data=True):
        attrs = ", ".join(f"{k}={q(val)}" for k, val in d.items() if k not in ("x", "y"))
        pos = f', pos="{d["x"]:.3f},{d["y"]:.3f}!"' if "x" in d and "y" in d else ""
        out.append(f"  {q(v)} [{attrs}{pos}];" if attrs or pos else f"  {q(v)};")
    for a, b, d in G.edges(data=True):
        attrs = ", ".join(f"{k}={q(val)}" for k, val in d.items())
        out.append(f"  {q(a)} {arrow} {q(b)}" + (f" [{attrs}]" if attrs else "") + ";")
    out.append("}")
    return "\n".join(out) + "\n"


def to_cytoscape(G: nx.Graph, scale: float = 400.0) -> dict:
    """Cytoscape.js / Cytoscape desktop JSON with node positions."""
    data = nx.cytoscape_data(_clean_attrs(G))
    for el in data["elements"]["nodes"]:
        d = el["data"]
        if "x" in d and "y" in d:
            el["position"] = {"x": float(d["x"]) * scale, "y": -float(d["y"]) * scale}
    return data


def read_graph(path, format: str | None = None) -> nx.Graph:
    """Read a graph written by :func:`write_graph` (GEXF, GraphML, GML, JSON, Cytoscape JSON, CSV)."""
    p = pathlib.Path(path)
    fmt = (format or p.suffix.lstrip(".")).lower()
    if fmt == "gexf":
        G = nx.read_gexf(p)
        for _, d in G.nodes(data=True):
            d.pop("viz", None)
        return G
    if fmt == "graphml":
        return nx.read_graphml(p)
    if fmt == "gml":
        return nx.read_gml(p)
    if fmt == "json":
        return nx.node_link_graph(json.loads(p.read_text(encoding="utf-8")), edges="edges")
    if fmt == "cyjs":
        return nx.cytoscape_graph(json.loads(p.read_text(encoding="utf-8")))
    if fmt == "csv":
        stem = p.stem[:-6] if p.stem.endswith("_nodes") or p.stem.endswith("_edges") else p.stem
        nodes = pd.read_csv(p.with_name(stem + "_nodes.csv"))
        edges = pd.read_csv(p.with_name(stem + "_edges.csv"))
        G = nx.DiGraph()
        for row in nodes.to_dict("records"):
            v = row.pop("id")
            G.add_node(v, **{k: val for k, val in row.items() if not (isinstance(val, float) and np.isnan(val))})
        for row in edges.to_dict("records"):
            a, b = row.pop("source"), row.pop("target")
            G.add_edge(a, b, **row)
        return G
    raise ValueError(f"unsupported graph format {fmt!r}")


def to_igraph(G: nx.Graph):
    """Convert to a python-igraph graph (node name in the ``name`` attribute)."""
    import igraph as ig

    return ig.Graph.from_networkx(_clean_attrs(G), vertex_attr_hashable="name")


def from_igraph(g) -> nx.Graph:
    """Convert a python-igraph graph back to networkx (``name`` becomes the node key)."""
    G = g.to_networkx()
    if "name" in g.vs.attributes():
        G = nx.relabel_nodes(G, {k: G.nodes[k]["name"] for k in G})
        for _, d in G.nodes(data=True):
            d.pop("name", None)
    return G
