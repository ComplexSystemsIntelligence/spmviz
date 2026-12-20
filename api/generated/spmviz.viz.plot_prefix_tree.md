> Node-link prefix tree with edges as wide as the number of sequences passing. Raw prefixes of a database or the pattern tree of mined patterns. Item colors;

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.viz.plot_prefix_tree.html

# spmviz.viz.plot_prefix_tree

spmviz.viz.plot_prefix_tree(*obj*, *ax=None*, *max_depth=4*, *min_count=1*, *anchor=None*, *color_by='item'*, *groups=None*, *positive=None*, *orient='left'*, *labels=True*, *top=14*, *width=(0.4,9.0)*, *max_children=None*, *title=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/viz/trees.html#plot_prefix_tree)

Node-link prefix tree with edges as wide as the number of sequences passing.

Parameters:

**obj**`SequenceDatabase` or `PatternSet`

Raw prefixes of a database or the pattern tree of mined patterns.

**color_by**{“item”, “entropy”, “contrast”}

Item colors; continuation entropy of the node (green = predictable next event, vermilion = branching point; *entropy tree*); or the log-ratio of two groups (`groups=`; *contrast tree*).

**orient**{“left”, “top”}

**min_count, max_children**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Drop rare nodes; keep only the most frequent children of every node.

Returns:

[`matplotlib.axes.Axes`](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes)

## Examples using `spmviz.viz.plot_prefix_tree`

!

[An everyday example: daily routines](https://complexsystemsintelligence.github.io/spmviz/auto_examples/01_basics/plot_02_daily_routines.html)

An everyday example: daily routines

!

[Where does the process branch? The continuation-entropy tree](https://complexsystemsintelligence.github.io/spmviz/auto_examples/03_trees/plot_02_entropy_tree.html)

Where does the process branch? The continuation-entropy tree

!

[Case study: the UWV unemployment-benefit application](https://complexsystemsintelligence.github.io/spmviz/auto_examples/07_applications/plot_02_clickstream_story.html)

Case study: the UWV unemployment-benefit application

!

[Case study: early warning in alarm management](https://complexsystemsintelligence.github.io/spmviz/auto_examples/07_applications/plot_03_alarm_early_warning.html)

Case study: early warning in alarm management
