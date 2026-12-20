> Layered (Sugiyama-style) layout with barycentric crossing reduction. Node attribute (or mapping) giving the layer; by default the BFS distance from sources (nodes without predecessors, or the start node "▶").

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.layout.layered_layout.html

# spmviz.layout.layered_layout

spmviz.layout.layered_layout(*G*, *layer=None*, *sweeps=8*, *orient='left'*, *sources=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/layout.html#layered_layout)

Layered (Sugiyama-style) layout with barycentric crossing reduction.

Parameters:

**G**`networkx``graph`

**layer**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str) or [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict), `optional`

Node attribute (or mapping) giving the layer; by default the BFS distance from `sources` (nodes without predecessors, or the start node `"▶"`).

**sweeps**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Down/up sweeps of the barycenter heuristic.

**orient**{“left”, “top”}
