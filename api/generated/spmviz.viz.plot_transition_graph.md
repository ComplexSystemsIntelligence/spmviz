> Directly-follows graph: node size = occurrences, edge width = transitions, color = probability. Keep the strongest edges only (the frequency slider of process-mining tools).

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.viz.plot_transition_graph.html

# spmviz.viz.plot_transition_graph

spmviz.viz.plot_transition_graph(*db*, *ax=None*, *min_count=1*, *min_probability=0.0*, *top_edges=60*, *layout='layered'*, *start_end=True*, *labels='count'*, *title=None*, *seed=0*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/viz/flows.html#plot_transition_graph)

Directly-follows graph: node size = occurrences, edge width = transitions, color = probability.

Parameters:

**min_count, min_probability**`filters``of``the``edges`

**top_edges**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Keep the strongest edges only (the frequency slider of process-mining tools).

**layout**{“layered”, “spring”, “circular”, “kamada_kawai”}

**labels**{“count”, “probability”, [`None`](https://docs.python.org/3/builtins/constants.html#None)}

Edge labels.

## Examples using `spmviz.viz.plot_transition_graph`

!

[Beyond the paper: fused similarities and pattern communities](https://complexsystemsintelligence.github.io/spmviz/auto_examples/02_nbvfs/plot_05_fused_similarity.html)

Beyond the paper: fused similarities and pattern communities

!

[Transition graphs, matrices and MatrixWave](https://complexsystemsintelligence.github.io/spmviz/auto_examples/04_flows/plot_02_transition_graph.html)

Transition graphs, matrices and MatrixWave

!

[Case study: the UWV unemployment-benefit application](https://complexsystemsintelligence.github.io/spmviz/auto_examples/07_applications/plot_02_clickstream_story.html)

Case study: the UWV unemployment-benefit application
