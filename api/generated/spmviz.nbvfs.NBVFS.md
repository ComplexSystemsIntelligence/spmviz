> Network-based visualisation of frequent sequences (WN, CM, TM and fused maps). Layout of the weighted network (method="wn").

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.nbvfs.NBVFS.html

# spmviz.nbvfs.NBVFS

classspmviz.nbvfs.NBVFS(*method='wn'*, *layout='circle'*, *weight='confidence'*, *mds='smacof'*, *similarity_weights=None*, *start_items=None*, *min_confidence=0.0*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/nbvfs.html#NBVFS)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Network-based visualisation of frequent sequences (WN, CM, TM and fused maps).

Parameters:

**method**{“wn”, “cm”, “tm”, “fused”}

**layout**{“circle”, “hierarchical”, “spring”}

Layout of the weighted network (`method="wn"`).

**weight**{“confidence”, “cumulative”}

Edge weight: extension confidence (paper) or cumulative confidence of the child (reference implementation).

**mds**{“smacof”, “classical”, “sklearn”, “umap”, “tsne”}

Projection of the CM, TM and fused maps.

**similarity_weights**[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)`of` 3 `floats`, `optional`

Weights of the confidence, transaction and content similarities of the fused map (`None`: similarity network fusion).

**start_items**`item` or [`list`](https://docs.python.org/3/builtins/stdtypes.html#list), `optional`

Restrict the pattern set to sequences starting with these events before fitting.

**min_confidence**[`float`](https://docs.python.org/3/builtins/functions.html#float)

WN: drop extensions (and their subtrees) with lower confidence.

**random_state**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Attributes:

**patterns_**`PatternSet`

**graph_**[`networkx.DiGraph`](https://networkx.org/documentation/stable/reference/classes/digraph.html#networkx.DiGraph)

Extension network with node coordinates `x`, `y`.

**coordinates_**[`numpy.ndarray`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)`of``shape` (`n_patterns`, 2)

Map coordinates in the order of `patterns_` (NaN for nodes removed by `min_confidence`).

**similarity_**[`numpy.ndarray`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) or [`None`](https://docs.python.org/3/builtins/constants.html#None)

The similarity that was projected (CM, TM, fused).

**stress_**[`float`](https://docs.python.org/3/builtins/functions.html#float) or [`None`](https://docs.python.org/3/builtins/constants.html#None)

Normalized stress of the MDS projection.

Examples

```
>>> import spmviz as sv
>>> db = sv.SequenceDatabase(["abcd", "abce", "abd", "acd", "bcd"])
>>> ps = sv.mine(db, 0.4)
>>> wn = NBVFS("wn").fit(ps)
>>> wn.graph_.number_of_edges() == len(ps) - len(ps.roots())
True
>>> tm = NBVFS("tm").fit(ps)
>>> tm.coordinates_.shape
(14, 2)

```

fit(*ps*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/nbvfs.html#NBVFS.fit)

Build the network and its coordinates.

plot(*ax=None*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/nbvfs.html#NBVFS.plot)

Draw the map (see [`spmviz.viz.plot_nbvfs()`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.viz.plot_nbvfs.html#spmviz.viz.plot_nbvfs) for the options).

propertypositions_

Node label → (x, y).

to_frame()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/nbvfs.html#NBVFS.to_frame)

Pattern table with the map coordinates.

to_html(*path=None*, *engine='plotly'*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/nbvfs.html#NBVFS.to_html)

Interactive version (plotly figure, or a pyvis page with `engine="pyvis"`).

write(*path*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/nbvfs.html#NBVFS.write)

Write the network with coordinates and visual attributes (GEXF, GraphML, JSON, …).
