# C The example gallery

> Every method of the toolbox has at least one runnable example script. The scripts generate or load their own data, explain the method in their comments, and end with a study of the main parameters.

Source: https://complexsystemsintelligence.github.io/spmviz/book/c-the-example-gallery.html

## Appendix C
The example gallery

Every method of the toolbox has at least one runnable example script. The scripts generate or load their own data, explain the method in their comments, and end with a study of the main parameters. The same scripts produce the gallery of the online documentation, the Jupyter notebooks, and every computed figure and code listing of this book. The tables below list them by folder of examples/, with the first figure of the book that each script produced.

### C.1 First steps: data, mining, constraints, files

Folder examples/01_basics/. The methods are described in chapter [2](https://complexsystemsintelligence.github.io/spmviz/book/02-sequences-patterns-and-their-mining.html#sequences-patterns-and-their-mining).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_first_steps.py | First steps: four sequences of the PrefixSpan paper | [2.2](https://complexsystemsintelligence.github.io/spmviz/book/02-sequences-patterns-and-their-mining.html#a-glyph-table-of-the-longest-frequent-sequences-of-the-prefixspan-database) |
|  |  |  |
| plot_02_daily_routines.py | An everyday example: daily routines | [2.4](https://complexsystemsintelligence.github.io/spmviz/book/02-sequences-patterns-and-their-mining.html#how-three-hundred-days-begin-the-sunburst-of-the-first-four-activities-rings-are-steps-angles-numbers-of-days) |
|  |  |  |
| plot_03_algorithms.py | Five algorithms, one answer | [2.7](https://complexsystemsintelligence.github.io/spmviz/book/02-sequences-patterns-and-their-mining.html#run-times-of-the-five-builtin-miners-on-a-thousand-webshop-journeys-all-return-the-same-patterns) |
|  |  |  |
| plot_04_constraints.py | Gaps, spans and time windows | [2.8](https://complexsystemsintelligence.github.io/spmviz/book/02-sequences-patterns-and-their-mining.html#sixty-days-as-rows-of-colored-activities-sorted-by-the-highlighted-patterns-wake-up-coffee-and-commute-work-whose-earliest-occurrences-are-marked) |
|  |  |  |
| plot_05_import_export.py | Import and export: pandas, SPMF, networkx, Gephi, Cytoscape | — |
|  |  |  |
|  |

### C.2 Network-based visualization of frequent sequences

Folder examples/02_nbvfs/. The methods are described in chapter [4](https://complexsystemsintelligence.github.io/spmviz/book/04-network-based-visualization-of-frequent.html#networkbased-visualization-of-frequent-sequences).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_weighted_network.py | NBVFS-WN: the weighted extension network | [4.1](https://complexsystemsintelligence.github.io/spmviz/book/04-network-based-visualization-of-frequent.html#nbvfswn-of-the-clickstream-sessions-starting-with-hours-worked-radial-layout-node-color-length-node-size-cumulative-confidence-edge-width-confidence) |
|  |  |  |
| plot_02_confidence_mds.py | NBVFS-CM: confidence-based MDS map | [4.4](https://complexsystemsintelligence.github.io/spmviz/book/04-network-based-visualization-of-frequent.html#nbvfscm-of-the-clickstream-with-three-start-events-highlighted-edges-join-every-sequence-to-its-parent-node-size-is-the-support) |
|  |  |  |
| plot_03_transaction_mds.py | NBVFS-TM: transaction-based MDS map | [4.6](https://complexsystemsintelligence.github.io/spmviz/book/04-network-based-visualization-of-frequent.html#nbvfstm-of-synthetic-alarm-floods-the-frequent-sequences-of-the-four-interleaved-subprocesses-form-four-clusters) |
|  |  |  |
| plot_04_alarm_log.py | The industrial alarm log of the paper | [4.9](https://complexsystemsintelligence.github.io/spmviz/book/04-network-based-visualization-of-frequent.html#nbvfswn-of-the-industrial-alarm-log-the-extension-tree-of-the-most-frequent-start-event-o) |
|  |  |  |
| plot_05_fused_similarity.py | Beyond the paper: fused similarities and pattern communities | [4.11](https://complexsystemsintelligence.github.io/spmviz/book/04-network-based-visualization-of-frequent.html#the-fused-map-similarity-network-fusion-of-the-confidence-transaction-and-content-similarities-of-the-synthetic-alarm-floods) |
|  |  |  |
|  |

### C.3 Trees: prefix trees, sunbursts, icicles, word trees

Folder examples/03_trees/. The methods are described in chapter [5](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#trees-of-prefixes-and-patterns).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_chess_sunburst.py | A spectacular sunburst: chess openings | [5.2](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#the-first-five-plies-of-games-from-an-opening-book-rings-are-plies-angles-are-numbers-of-games) |
|  |  |  |
| plot_02_entropy_tree.py | Where does the process branch? The continuation-entropy tree | [5.5](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#the-continuationentropy-tree-of-a-thousand-webshop-journeys-green-nodes-have-a-predictable-next-page-vermilion-nodes-are-decision-points) |
|  |  |  |
| plot_03_word_tree.py | Word trees around a pivot | [5.6](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#the-double-tree-of-the-cart-page-the-steps-before-left-read-backwards-and-after-right-the-first-visit-to-the-cart) |
|  |  |  |
| plot_04_contrast_tree.py | Comparing two groups: contrast sunburst | [5.9](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#the-contrast-sunburst-of-desktop-blue-and-mobile-vermilion-visitors) |
|  |  |  |
| plot_05_lifeflow_icicle.py | Time-aware icicles (LifeFlow) | [5.11](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#lifeflow-of-the-daily-routines-every-activity-at-the-mean-time-since-waking-up-hours) |
|  |  |  |
|  |

### C.4 Flows: Sankey diagrams, transition graphs, higher-order networks

Folder examples/04_flows/. The methods are described in chapter [6](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#flows-and-transitions).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_sankey.py | Sankey diagram of web-shop journeys | [6.1](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#sankey-diagram-of-a-thousand-webshop-journeys-six-pages-per-step-white-boxes-collect-the-visitors-who-leave) |
|  |  |  |
| plot_02_transition_graph.py | Transition graphs, matrices and MatrixWave | [6.4](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#the-directlyfollows-graph-of-the-web-shop-with-its-strongest-transitions-the-two-white-nodes-mark-the-start-and-the-end-of-the-journeys) |
|  |  |  |
| plot_03_chord.py | Chord diagram of everyday transitions | [6.8](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#the-chord-diagram-of-the-transitions-of-three-hundred-days-ribbons-colored-by-their-source-activity) |
|  |  |  |
| plot_04_growth_sankey.py | How support splits when sequences grow | [6.10](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#the-growth-sankey-of-the-frequent-sequences-that-start-with-wake-up-columns-are-lengths-ribbons-carry-supports-stop-collects-the-support-not-continued-by-a-drawn-child) |
|  |  |  |
| plot_05_higher_order_network.py | Pattern-induced higher-order networks: when history matters | [6.12](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#the-patterninduced-higherorder-network-of-the-daily-routines-activities-and-memory-nodes-ringed-such-as-workcommute) |
|  |  |  |
|  |

### C.5 Maps and matrices of pattern sets

Folder examples/05_maps/. The methods are described in chapter [7](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#matrices-maps-and-sets).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_incidence_similarity.py | Matrices of a pattern set | [7.1](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#seriated-patternsequence-incidence-matrix-of-the-synthetic-alarm-floods-four-blocks-four-cascades) |
|  |  |  |
| plot_02_rules_matrix.py | Sequential rules as a grouped matrix | [7.4](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#grouped-matrix-of-the-sequential-rules-of-the-alarm-floods-antecedents-in-columns-consequents-in-rows-balloon-area-support-color-lift) |
|  |  |  |
| plot_03_measure_scatter.py | Patterns in the plane of two measures | [7.6](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#the-clickstream-patterns-by-relative-support-and-confidence-grey-lines-join-every-pattern-to-its-parent) |
|  |  |  |
| plot_04_landscape.py | Pattern landscapes | [7.8](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#the-pattern-landscape-of-the-synthetic-alarm-floods-supportweighted-density-of-the-transaction-map-peaks-named-after-their-most-supported-long-patterns) |
|  |  |  |
| plot_05_lattice_upset.py | Lattices and UpSet plots | [7.10](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#the-containment-lattice-of-the-dailyroutine-patterns-one-row-per-length-edges-to-oneitem-superpatterns-closed-patterns-ringed) |
|  |  |  |
|  |

### C.6 Sequences: index plots, logos, arcs, episodes, summaries

Folder examples/06_sequences/. The methods are described in chapter [8](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#sequence-views-and-summaries).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_index_plot.py | Sequence index plots with pattern occurrences | [8.1](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#index-plot-of-eighty-alarm-floods-sorted-by-two-highlighted-patterns-whose-earliest-occurrences-are-marked) |
|  |  |  |
| plot_02_chronogram_frequency.py | Chronograms and sequence frequency plots | [8.3](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#the-state-distribution-plot-chronogram-of-the-daily-routines-with-the-crosssectional-entropy-line-right-axis) |
|  |  |  |
| plot_03_dotted_chart.py | Dotted chart of alarm floods | [8.5](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#dotted-chart-of-alarm-floods-time-since-the-start-of-each-flood-the-line-follows-the-pump-cascade) |
|  |  |  |
| plot_04_sequence_logo.py | Sequence logos | [8.7](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#sequence-logo-of-the-webshop-journeys-around-the-first-visit-to-the-cart-heights-in-bits) |
|  |  |  |
| plot_05_arc_diagram.py | Arc diagram of a melody | [8.9](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#arc-diagram-of-ode-to-joy-repeats-of-at-least-three-notes) |
|  |  |  |
| plot_06_episodes.py | Episodes in one long alarm stream | [8.11](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#minimal-occurrences-of-the-eight-most-frequent-serial-episodes-of-the-busiest-day-of-the-alarm-log-window-ten-minutes-the-numbers-are-winepi-frequencies) |
|  |  |  |
| plot_07_mdl_summary.py | A summary in a few patterns: MDL | [8.12](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#the-mdl-cover-of-forty-days-every-run-of-activities-is-colored-by-the-summary-pattern-that-covers-it) |
|  |  |  |
|  |

### C.7 Applications and benchmarks

Folder examples/07_applications/. The methods are described in chapter [10](https://complexsystemsintelligence.github.io/spmviz/book/10-benchmarks-and-case-studies.html#benchmarks-and-case-studies).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_benchmarks.py | Benchmark databases of sequential pattern mining | [10.1](https://complexsystemsintelligence.github.io/spmviz/book/10-benchmarks-and-case-studies.html#the-sign-benchmark-the-cm-map-of-its-frequent-sequences-of-length-at-least-two-left-and-the-sunburst-of-the-first-three-signs-of-its-utterances-right) |
|  |  |  |
| plot_02_clickstream_story.py | Case study: the UWV unemployment-benefit application | [10.2](https://complexsystemsintelligence.github.io/spmviz/book/10-benchmarks-and-case-studies.html#the-first-five-steps-of-the-sessions-as-a-sankey-diagram) |
|  |  |  |
| plot_03_alarm_early_warning.py | Case study: early warning in alarm management | [10.6](https://complexsystemsintelligence.github.io/spmviz/book/10-benchmarks-and-case-studies.html#frequent-scenarios-starting-with-the-operator-action-o-the-three-most-frequent-continuations-of-every-node-edge-width-proportional-to-the-support) |
|  |  |  |
| plot_04_interactive.py | Interactive figures | — |
|  |  |  |
|  |
