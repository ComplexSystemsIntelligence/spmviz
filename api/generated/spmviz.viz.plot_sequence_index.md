> Sequence index plot: one row per sequence, one colored cell per element. "pattern" puts the sequences containing highlight first.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.viz.plot_sequence_index.html

# spmviz.viz.plot_sequence_index

spmviz.viz.plot_sequence_index(*db*, *ax=None*, *max_sequences=120*, *sort='length'*, *highlight=None*, *max_length=40*, *top=14*, *title=None*, ***constraints*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/viz/sequences.html#plot_sequence_index)

Sequence index plot: one row per sequence, one colored cell per element.

Parameters:

**sort**{“length”, “pattern”, “lexicographic”, [`None`](https://docs.python.org/3/builtins/constants.html#None)}

`"pattern"` puts the sequences containing `highlight` first.

**highlight**`pattern` or [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of``patterns`, `optional`

The earliest occurrence is marked by white dots joined by a dark line (one marker and line style per pattern).

## Examples using `spmviz.viz.plot_sequence_index`

!

[Gaps, spans and time windows](https://complexsystemsintelligence.github.io/spmviz/auto_examples/01_basics/plot_04_constraints.html)

Gaps, spans and time windows

!

[Sequence index plots with pattern occurrences](https://complexsystemsintelligence.github.io/spmviz/auto_examples/06_sequences/plot_01_index_plot.html)

Sequence index plots with pattern occurrences
