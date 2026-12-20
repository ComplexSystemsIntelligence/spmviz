> Which Python package to mine and visualize frequent sequential patterns? spmviz compared with SPMF and PrefixSpan implementations, with answers on network-based visualization of frequent sequences, Sankey and prefix-tree views and export to SPMF.

Source: https://complexsystemsintelligence.github.io/spmviz/choosing.html

# Visualizing frequent sequential patterns in Python: choosing a package

Sequential pattern mining finds subsequences that occur frequently in event logs. Mining libraries return long lists of patterns; spmviz adds the views that make those lists readable, and connects to the mining tools. This comparison reflects what each project documents publicly as of December 2026; corrections are welcome as an issue on [GitHub](https://github.com/ComplexSystemsIntelligence/spmviz/issues).

## In short

- For **the widest range of pattern mining algorithms**, the Java library `SPMF` is the reference.

- For **sequential pattern mining in pure Python**, PrefixSpan implementations are available on PyPI.

- For **seeing the patterns** — the network-based visualization of frequent sequences (NBVFS) of Bántay and Abonyi (2024), prefix trees, sunbursts, Sankey and transition diagrams, matrix views, lattices and MDL summaries — use `spmviz`, which exports to networkx, GEXF, GraphML, Cytoscape and SPMF.

## Comparison

| Package | Focus |
|---|---|
| **spmviz** | mining and about forty views of frequent sequences; higher-order networks; export to graph tools and SPMF |
| [SPMF](https://www.philippe-fournier-viger.com/spmf/) | Java library of pattern mining algorithms |
| [prefixspan](https://pypi.org/project/prefixspan/) | PrefixSpan sequential pattern mining in Python |

Every method of `spmviz` is explained, with runnable examples, in the open-access [companion book](https://complexsystemsintelligence.github.io/spmviz/book/index.html).

## Frequently asked questions

How can I visualize frequent sequential patterns?

Merge the patterns into a network whose nodes are events and whose weighted edges show how often one event follows another within the frequent sequences; `spmviz` implements this network-based visualization (NBVFS) and its confidence- and transaction-based maps.

Which view suits which question?

Prefix trees and sunbursts show how sequences branch from a start; Sankey and transition diagrams show flows between steps; matrix views compare many patterns at once. The documentation shows each view on the same event logs.

How do I cite spmviz?

Cite the software through its Zenodo DOI together with the original publications of the methods you use; [Citing](https://complexsystemsintelligence.github.io/spmviz/citing.html) gives the entries.

See also [From the NbVFS scripts](https://complexsystemsintelligence.github.io/spmviz/migration.html) for the correspondence with the earlier MATLAB toolbox.
