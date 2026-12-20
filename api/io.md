> Import and export of sequence databases, pattern sets and graphs. SPMF (-1 / -2, @ITEM labels, <t> timestamps, utilities ignored), CSV event logs, XES, pandas, pm4py

Source: https://complexsystemsintelligence.github.io/spmviz/api/io.html

# Import and export

Import and export of sequence databases, pattern sets and graphs.

| object | formats |
|---|---|
| SequenceDatabase | SPMF (`-1`/`-2`, `@ITEM` labels, `<t>` timestamps, utilities ignored), CSV event logs, XES, pandas, pm4py |
| PatternSet | SPMF output (`#SUP`, `#SID`), CSV, JSON, Excel |
| graphs | GEXF (Gephi, with positions, colors, sizes), GraphML, GML, node-link JSON, Cytoscape JSON (with positions), Graphviz DOT, Pajek, CSV/Excel node and edge tables, igraph |

SPMF, CSV, JSON, XES, GEXF, GraphML, GML, Cytoscape, DOT, Pajek, Excel, igraph.

## Functions

| [`from_igraph`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.io.from_igraph.html#spmviz.io.from_igraph)(g) | Convert a python-igraph graph back to networkx (`name`becomes the node key). |
|---|---|
| [`read_graph`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.io.read_graph.html#spmviz.io.read_graph)(path[, format]) | Read a graph written by [`write_graph()`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.io.write_graph.html#spmviz.io.write_graph) (GEXF, GraphML, GML, JSON, Cytoscape JSON, CSV). |
| [`read_patterns`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.io.read_patterns.html#spmviz.io.read_patterns)(path[, db]) | Read a pattern set written by [`write_patterns()`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.io.write_patterns.html#spmviz.io.write_patterns) or by SPMF (`#SUP`/`#SID` lines). |
| [`read_spmf`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.io.read_spmf.html#spmviz.io.read_spmf)(path[, name]) | Read a sequence database in SPMF format. |
| [`read_xes`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.io.read_xes.html#spmviz.io.read_xes)(path[, case_key, activity_key, ...]) | Read an XES event log (IEEE 1849) without external dependencies. |
| [`to_cytoscape`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.io.to_cytoscape.html#spmviz.io.to_cytoscape)(G[, scale]) | Cytoscape.js / Cytoscape desktop JSON with node positions. |
| [`to_igraph`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.io.to_igraph.html#spmviz.io.to_igraph)(G) | Convert to a python-igraph graph (node name in the `name` attribute). |
| [`write_graph`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.io.write_graph.html#spmviz.io.write_graph)(G, path[, format, scale]) | Write a graph with all node and edge attributes (format from the extension). |
| [`write_patterns`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.io.write_patterns.html#spmviz.io.write_patterns)(ps, path[, sids]) | Write a pattern set; the format follows the extension. |
| [`write_spmf`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.io.write_spmf.html#spmviz.io.write_spmf)(db, path[, timestamps]) | Write a database in SPMF format. |
| [`write_xes`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.io.write_xes.html#spmviz.io.write_xes)(db, path) | Write a database as an XES event log (one trace per sequence, one event per item). |
