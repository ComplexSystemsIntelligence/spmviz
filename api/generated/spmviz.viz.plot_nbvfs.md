> "auto" labels everything up to 40 nodes, otherwise the 25 most supported; an int labels that many; a list labels the given patterns. Label text: the added event (default of the WN map) or the whole sequence.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.viz.plot_nbvfs.html

# spmviz.viz.plot_nbvfs

spmviz.viz.plot_nbvfs(*model*, *ax=None*, *labels='auto'*, *label_style=None*, *start_items=None*, *context=True*, *min_confidence=None*, *color_by=None*, *size_by=None*, *node_size=(18,260)*, *edge_width=(0.3,3.2)*, *legend=True*, *rings=True*, *title=None*, *fontsize=7.5*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/viz/nbvfs.html#plot_nbvfs)

Draw a fitted `NBVFS` map.

Parameters:

**model**`NBVFS`

A fitted model.

**labels**“auto”, [`int`](https://docs.python.org/3/builtins/functions.html#int), [`list`](https://docs.python.org/3/builtins/stdtypes.html#list) or [`None`](https://docs.python.org/3/builtins/constants.html#None)

`"auto"` labels everything up to 40 nodes, otherwise the 25 most supported; an int labels that many; a list labels the given patterns.

**label_style**{“added”, “full”}, `optional`

Label text: the added event (default of the WN map) or the whole sequence.

**start_items**`item` or [`list`](https://docs.python.org/3/builtins/stdtypes.html#list), `optional`

Highlight the sequences starting with these events (the filter of the paper); with `context=True` the others stay as faint gray dots.

**min_confidence**[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

Hide edges with lower confidence.

**color_by**{“length”, “start”, “confidence”, “support”}, `optional`

Default: length for WN, starting event for the MDS maps.

**size_by**{“support”, “cum_confidence”, “confidence”}, `optional`

Default: cumulative confidence for WN, support for the MDS maps.

**node_size, edge_width**([`min`](https://docs.python.org/3/builtins/functions.html#min), [`max`](https://docs.python.org/3/builtins/functions.html#max))

**legend, rings**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Legend of the colors; guide circles of the WN circle layout.

Returns:

[`matplotlib.axes.Axes`](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes)

## Examples using `spmviz.viz.plot_nbvfs`

!

[Benchmark databases of sequential pattern mining](https://complexsystemsintelligence.github.io/spmviz/auto_examples/07_applications/plot_01_benchmarks.html)

Benchmark databases of sequential pattern mining
