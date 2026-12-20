> Network-based visualisation of frequent sequences (NBVFS). Bántay, L., Abonyi, J. (2024). Network-based visualisation of frequent sequences. PLOS ONE 19(5): e0301262. https://doi.org/10.1371/journal.pone.0301262

Source: https://complexsystemsintelligence.github.io/spmviz/api/nbvfs.html

# NBVFS maps

Network-based visualisation of frequent sequences (NBVFS).

Bántay, L., Abonyi, J. (2024). Network-based visualisation of frequent sequences. PLOS ONE 19(5): e0301262. [https://doi.org/10.1371/journal.pone.0301262](https://doi.org/10.1371/journal.pone.0301262)

Three maps of a set of frequent sequences:

- **WN** — weighted extension network: nodes are the sequences, edges join every sequence to its one-event extensions with the extension confidence as weight; *circle* (starting event in the center, rings by length) or *hierarchical* (top-down by length) layout.

- **CM** — confidence-based MDS: the confidence adjacency is enriched with max-product transitive similarities of non-adjacent sequences and projected by metric MDS of $\mathbf{D}=\mathbf{1}-\mathbf{A}^*$.

- **TM** — transaction-based MDS: Jaccard similarity of the supporting sequence sets; sequences that occur in the same traces form clusters.

`method="fused"` adds the fusion of the confidence, transaction and content similarities (similarity network fusion), answering the paper’s call for combined similarity measures.

The WN, CM, TM and fused maps of Bántay and Abonyi (2024).

## Classes

| [`NBVFS`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.nbvfs.NBVFS.html#spmviz.nbvfs.NBVFS)([method, layout, weight, mds, ...]) | Network-based visualisation of frequent sequences (WN, CM, TM and fused maps). |
|---|---|
