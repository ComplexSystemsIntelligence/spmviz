> Continuation statistics of every pattern: entropy, normalized entropy, most likely next items.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.continuation_table.html

# spmviz.measures.continuation_table

spmviz.measures.continuation_table(*ps*, *include_end=True*, *top=3*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/measures.html#continuation_table)

Continuation statistics of every pattern: entropy, normalized entropy, most likely next items.

The normalized entropy divides by $\log_2$ of the number of possible outcomes (alphabet plus end), so 0 means a deterministic continuation and 1 a uniform one.

## Examples using `spmviz.measures.continuation_table`

!

[Where does the process branch? The continuation-entropy tree](https://complexsystemsintelligence.github.io/spmviz/auto_examples/03_trees/plot_02_entropy_tree.html)

Where does the process branch? The continuation-entropy tree
