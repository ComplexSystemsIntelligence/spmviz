> Distribution of the element that follows an occurrence of a pattern. Constraints of the occurrence (e.g. Constraints(max_gap=1) for contiguous patterns).

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.continuation.html

# spmviz.measures.continuation

spmviz.measures.continuation(*db*, *pattern*, *constraints=None*, *include_end=True*, *occurrence='first'*, *normalize=True*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/measures.html#continuation)

Distribution of the element that follows an occurrence of a pattern.

Parameters:

**db**`SequenceDatabase`

**pattern**`pattern`

**constraints**`Constraints`, `optional`

Constraints of the occurrence (e.g. `Constraints(max_gap=1)` for contiguous patterns).

**include_end**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Count the end of the sequence as the outcome [`END`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.END.html#spmviz.measures.END) (`"$"`).

**occurrence**{“first”, “all”}

Use the earliest-ending occurrence per sequence or every occurrence end.

**normalize**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Return probabilities instead of counts.

Returns:

[`pandas.Series`](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)

Indexed by item (and `"$"`), sorted decreasingly. Items of a next element with several items share its unit weight.

Examples

```
>>> db = SequenceDatabase(["abc", "abd", "ab", "acd"])
>>> continuation(db, "a b").to_dict()
{'c': 0.3333333333333333, 'd': 0.3333333333333333, '$': 0.3333333333333333}

```
