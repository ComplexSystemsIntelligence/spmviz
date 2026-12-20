> Groups of patterns that tend to occur in the same sequences (sub-processes). Louvain communities (Blondel et al., 2008) of the similarity graph.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.networks.pattern_communities.html

# spmviz.networks.pattern_communities

spmviz.networks.pattern_communities(*ps*, *similarity='transaction'*, *knn=8*, *threshold=None*, *resolution=1.0*, *seed=0*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/networks.html#pattern_communities)

Groups of patterns that tend to occur in the same sequences (sub-processes).

Louvain communities (Blondel et al., 2008) of the similarity graph. With the transaction similarity, a community gathers patterns supported by the same traces: the events of a sub-process running in parallel with others, the question that motivated the NBVFS-TM map.

Returns:

**labels**[`numpy.ndarray`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Community of every pattern (0 = largest).

**modularity**[`float`](https://docs.python.org/3/builtins/functions.html#float)

**graph**[`networkx.Graph`](https://networkx.org/documentation/stable/reference/classes/graph.html#networkx.Graph)

The similarity graph with a `community` node attribute.

## Examples using `spmviz.networks.pattern_communities`

!

[Beyond the paper: fused similarities and pattern communities](https://complexsystemsintelligence.github.io/spmviz/auto_examples/02_nbvfs/plot_05_fused_similarity.html)

Beyond the paper: fused similarities and pattern communities
