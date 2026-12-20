> Mine frequent sequential patterns with PrefixSpan. Relative (float in (0, 1]) or absolute (int) minimum support. Bounds on the number of items of the reported patterns.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.prefixspan.html

# spmviz.mining.prefixspan

spmviz.mining.prefixspan(*db*, *min_support=0.1*, *max_length=None*, *min_length=1*, *min_gap=None*, *max_gap=None*, *max_span=None*, *gap_unit='index'*, *top_k=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/mining/prefixspan.html#prefixspan)

Mine frequent sequential patterns with PrefixSpan.

Parameters:

**db**`SequenceDatabase`

**min_support**[`float`](https://docs.python.org/3/builtins/functions.html#float) or [`int`](https://docs.python.org/3/builtins/functions.html#int)

Relative (float in (0, 1]) or absolute (int) minimum support.

**max_length, min_length**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Bounds on the number of items of the reported patterns.

**min_gap, max_gap, max_span, gap_unit**

Occurrence constraints (see `spmviz.Constraints`).

**top_k**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Return the `top_k` most frequent patterns instead (`min_support` is then a floor); ties at the k-th support are all kept.

Returns:

`PatternSet`

Examples

```
>>> import spmviz as sv
>>> db = sv.SequenceDatabase(["abcb", "abbc", "bca"])
>>> ps = prefixspan(db, min_support=2)
>>> ps.support_of("a b c")
2

```
