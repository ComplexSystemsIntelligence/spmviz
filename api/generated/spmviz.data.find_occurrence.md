> Element indices of the earliest-ending occurrence of a pattern, or None. Or the keywords min_gap, max_gap, max_span, gap_unit. Timestamps of the elements, required when gap_unit="time".

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.find_occurrence.html

# spmviz.data.find_occurrence

spmviz.data.find_occurrence(*sequence*, *pattern*, *constraints=None*, *times=None*, *start=0*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#find_occurrence)

Element indices of the earliest-ending occurrence of a pattern, or `None`.

Parameters:

**sequence**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of``itemsets`

**pattern**`pattern`

**constraints**[`Constraints`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.Constraints.html#spmviz.data.Constraints), `optional`

Or the keywords `min_gap`, `max_gap`, `max_span`, `gap_unit`.

**times**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of`[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

Timestamps of the elements, required when `gap_unit="time"`.

**start**[`int`](https://docs.python.org/3/builtins/functions.html#int)

First element index that may be matched.

Examples

```
>>> find_occurrence(["a", "b", "x", "c"], "a c")
[0, 3]
>>> find_occurrence(["a", "b", "x", "c"], "a c", max_gap=2) is None
True

```
