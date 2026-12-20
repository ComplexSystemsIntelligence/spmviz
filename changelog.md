> Release history of spmviz: new methods, changes and fixes in every version.

Source: https://complexsystemsintelligence.github.io/spmviz/changelog.html

# Changelog

## Changelog

### 1.0.1 (2026-11-29)

- First release archived on Zenodo, with a DOI.

- Documentation and web book: program links (Colab, Binder, downloads, GitHub sources) open in a new tab.

### 1.0 (2026-11-29) — first release

- The network-based visualization of frequent sequences of Bántay and Abonyi (PLOS ONE 19(5): e0301262, 2024) as an estimator, `NBVFS`: the weighted extension network (WN, radial and hierarchical layouts, confidence pruning), the confidence-based map (CM, max-product closure) and the transaction-based map (TM, Jaccard similarity), embedded by SMACOF or classical scaling with their stress. The two logs of the paper are bundled.

- New: a fused map (similarity network fusion of the confidence, transaction and content similarities), Louvain pattern communities and their sub-logs.

- Five sequential pattern miners in pure Python — PrefixSpan, SPAM, CM-SPAM, SPADE and GSP — with gap, span and time constraints, itemsets and timestamps; closed, maximal and generator patterns; top-k mining; sequential rules; WINEPI/MINEPI episodes. All miners return identical results, checked against brute-force enumeration.

- Adapters to the `prefixspan`, `seq2pat` and `gsppy` packages and to the SPMF Java library.

- Nearly forty static views (`spmviz.viz`): glyph tables, prefix and pattern trees, sunbursts, icicles, LifeFlow, double trees, Sankey diagrams, directly-follows graphs, transition matrices, MatrixWave, chord diagrams, incidence and similarity matrices, grouped rule matrices, measure scatter plots, lattices, UpSet plots, sequence index plots, chronograms, sequence frequency plots, dotted charts, sequence logos, arc diagrams, episode timelines, MDL cover plots, prediction views and an overview dashboard; interactive plotly and pyvis twins (`spmviz.interactive`).

- New views: the continuation-entropy tree, the contrast sunburst with emerging-pattern statistics, the growth Sankey of the extension tree, pattern-induced higher-order networks (BuildHON with a support-dependent KL threshold) and pattern landscapes.

- MDL summaries of contiguous patterns and next-event prediction from the longest matching frequent sequence.

- Data exchange (`spmviz.io`): pandas event logs, wide tables, strings, SPMF, XES and pm4py in; pandas, CSV, JSON, Excel, SPMF, XES out; every graph as NetworkX with export to GEXF (Gephi), GraphML, GML, Cytoscape JSON, node-link JSON, DOT, Pajek and igraph.

- Data sets: the UWV click-stream (BPI Challenge 2016) and the alkylation-plant alarm log of the paper, the PrefixSpan and Agrawal–Srikant textbook databases, melodies, chess openings, generators of daily routines, web-shop journeys, alarm cascades and planted patterns, and a downloader of nine SPMF benchmark databases.

- 36 gallery examples, Sphinx documentation and the companion book (PDF, EPUB and web edition) *Mining and Visualizing Frequent Sequences in Python*.
