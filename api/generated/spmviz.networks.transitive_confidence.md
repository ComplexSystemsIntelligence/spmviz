> Max-product transitive closure A^* (NBVFS-CM). The similarity of two patterns that are not adjacent is the largest product of confidences along a path between them;

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.networks.transitive_confidence.html

# spmviz.networks.transitive_confidence

spmviz.networks.transitive_confidence(*A*, *symmetric=True*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/networks.html#transitive_confidence)

Max-product transitive closure $\mathbf{A}^{*}$ (NBVFS-CM).

The similarity of two patterns that are not adjacent is the largest product of confidences along a path between them; with `symmetric=True` the extension network is treated as undirected (`max(A,A.T)`), as in the paper. One Floyd–Warshall pass in the (max, ×) semiring gives the closure because all weights lie in [0, 1].

## Examples using `spmviz.networks.transitive_confidence`

!

[NBVFS-CM: confidence-based MDS map](https://complexsystemsintelligence.github.io/spmviz/auto_examples/02_nbvfs/plot_02_confidence_mds.html)

NBVFS-CM: confidence-based MDS map
