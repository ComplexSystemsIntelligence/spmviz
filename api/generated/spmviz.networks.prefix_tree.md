> Trie of the sequences (the aggregation behind sunbursts, icicles, LifeFlow and word trees). Prune nodes passed by fewer sequences.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.networks.prefix_tree.html

# spmviz.networks.prefix_tree

spmviz.networks.prefix_tree(*db*, *max_depth=None*, *min_count=1*, *anchor=None*, *direction='forward'*, *with_end=True*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/networks.html#prefix_tree)

Trie of the sequences (the aggregation behind sunbursts, icicles, LifeFlow and word trees).

Parameters:

**db**`SequenceDatabase`

**max_depth**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

**min_count**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Prune nodes passed by fewer sequences.

**anchor**`pattern`, `optional`

Start every sequence at the end (`direction="forward"`) or the start (`"backward"`) of the first occurrence of this pattern; sequences without it are skipped. This gives the two halves of a word tree.

**direction**{“forward”, “backward”}

**with_end**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Count the sequences that end at each node (`n_end`).

Returns:

[`networkx.DiGraph`](https://networkx.org/documentation/stable/reference/classes/digraph.html#networkx.DiGraph)

Rooted at `"∅"`; node attributes `item` (token), `depth`, `count`, `n_end`, `path` (text), `mean_time` (elapsed time from the anchor or the start, element index units without timestamps) and `entropy` of the continuation at the node (bits, end included).
