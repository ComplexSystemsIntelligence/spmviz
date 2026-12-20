> Selected patterns (length at least 2), in code-table order. Description length (bits) with the selected patterns and with singletons only. Number of times each code (pattern tuple or singleton) is used in the cover.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.summary.MDLSummary.html

# spmviz.summary.MDLSummary

classspmviz.summary.MDLSummary(*patterns*, *total_length*, *baseline_length*, *usage*, *covers*, *history*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/summary.html#MDLSummary)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Result of [`mdl_summary()`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.summary.mdl_summary.html#spmviz.summary.mdl_summary).

Attributes:

**patterns**`PatternSet`

Selected patterns (length at least 2), in code-table order.

**total_length, baseline_length**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Description length (bits) with the selected patterns and with singletons only.

**usage**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

Number of times each code (pattern tuple or singleton) is used in the cover.

**covers**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of` (`start`, `stop`, [`code`](https://docs.python.org/3/library/code.html#module-code))

Cover of every sequence; `code` is a pattern index (>= 0) or -1 for a singleton.

**history**[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)

Accepted candidates with the description length after each acceptance.

propertycompression

Relative description length, total / baseline (smaller is better).
