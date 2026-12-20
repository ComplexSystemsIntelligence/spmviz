> Directly-follows graph (first-order transitions; process mining DFG, Markov chain).

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.networks.transition_graph.html

# spmviz.networks.transition_graph

spmviz.networks.transition_graph(*db*, *min_count=1*, *start_end=True*, *self_loops=True*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/networks.html#transition_graph)

Directly-follows graph (first-order transitions; process mining DFG, Markov chain).

Edge `a→b` counts the pairs of consecutive elements with `a` in the first and `b` in the second (an element with several items contributes all pairs). With `start_end` the artificial nodes `"▶"` and `"$"` mark the first and last elements. Edge attributes: `count`, `probability` (row-normalized), `n_sequences` (sequences containing the transition); node attributes: `count` (occurrences), `n_sequences`.

## Examples using `spmviz.networks.transition_graph`

!

[Transition graphs, matrices and MatrixWave](https://complexsystemsintelligence.github.io/spmviz/auto_examples/04_flows/plot_02_transition_graph.html)

Transition graphs, matrices and MatrixWave
