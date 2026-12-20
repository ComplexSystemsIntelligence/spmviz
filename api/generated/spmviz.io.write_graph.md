> Write a graph with all node and edge attributes (format from the extension). .gexf also writes Gephi’s viz position (from x, y), color (from color or start / item colors) and size (from support);.cyjs writes Cytoscape JSON with…

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.io.write_graph.html

# spmviz.io.write_graph

spmviz.io.write_graph(*G*, *path*, *format=None*, *scale=400.0*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/io.html#write_graph)

Write a graph with all node and edge attributes (format from the extension).

`.gexf` also writes Gephi’s `viz` position (from `x`, `y`), color (from `color` or `start`/`item` colors) and size (from `support`); `.cyjs` writes Cytoscape JSON with positions; `.csv` and `.xlsx` write node and edge tables (`<name>_nodes.csv`/`<name>_edges.csv` or two sheets); `.dot` writes Graphviz.
