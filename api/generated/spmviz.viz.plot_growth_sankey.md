> How support splits when frequent sequences grow (support flows of the extension network). Column k holds the patterns of length k (the top most supported children of each kept pattern);

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.viz.plot_growth_sankey.html

# spmviz.viz.plot_growth_sankey

spmviz.viz.plot_growth_sankey(*ps*, *ax=None*, *start_items=None*, *max_length=4*, *top=6*, *title=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/viz/flows.html#plot_growth_sankey)

How support splits when frequent sequences grow (support flows of the extension network).

Column `k` holds the patterns of length `k` (the `top` most supported children of each kept pattern); a ribbon carries the support of a child from its parent. The rest of a parent’s support (sequences in which it is not extended by a kept child) flows to *stop*.

## Examples using `spmviz.viz.plot_growth_sankey`

!

[How support splits when sequences grow](https://complexsystemsintelligence.github.io/spmviz/auto_examples/04_flows/plot_04_growth_sankey.html)

How support splits when sequences grow
