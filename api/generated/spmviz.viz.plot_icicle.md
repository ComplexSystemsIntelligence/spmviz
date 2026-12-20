> Icicle plot of the prefix tree (CoreFlow/LifeFlow style). Columns are depths (or, with time_aware=True, the mean elapsed time from the start, as in LifeFlow), heights are numbers of sequences.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.viz.plot_icicle.html

# spmviz.viz.plot_icicle

spmviz.viz.plot_icicle(*obj*, *ax=None*, *max_depth=5*, *min_count=1*, *color_by='item'*, *time_aware=False*, *anchor=None*, *groups=None*, *positive=None*, *top=14*, *min_label=0.035*, *max_children=None*, *title=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/viz/trees.html#plot_icicle)

Icicle plot of the prefix tree (CoreFlow/LifeFlow style).

Columns are depths (or, with `time_aware=True`, the mean elapsed time from the start, as in LifeFlow), heights are numbers of sequences.

## Examples using `spmviz.viz.plot_icicle`

!

[A spectacular sunburst: chess openings](https://complexsystemsintelligence.github.io/spmviz/auto_examples/03_trees/plot_01_chess_sunburst.html)

A spectacular sunburst: chess openings

!

[Time-aware icicles (LifeFlow)](https://complexsystemsintelligence.github.io/spmviz/auto_examples/03_trees/plot_05_lifeflow_icicle.html)

Time-aware icicles (LifeFlow)
