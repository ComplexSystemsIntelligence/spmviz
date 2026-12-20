> Greedy MDL selection of contiguous patterns. Candidates; by default the contiguous patterns (max_gap=1) of db with min_support and max_length. Gapped candidates are ignored.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.summary.mdl_summary.html

# spmviz.summary.mdl_summary

spmviz.summary.mdl_summary(*db*, *ps=None*, *max_patterns=30*, *min_support=0.02*, *max_length=8*, *prune=True*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/summary.html#mdl_summary)

Greedy MDL selection of contiguous patterns.

Parameters:

**db**`SequenceDatabase`

**ps**`PatternSet`, `optional`

Candidates; by default the contiguous patterns (`max_gap=1`) of `db` with `min_support` and `max_length`. Gapped candidates are ignored.

**max_patterns**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Stop after accepting this many patterns.

**prune**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

After the greedy pass, drop accepted patterns whose removal shortens the description.

Returns:

[`MDLSummary`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.summary.MDLSummary.html#spmviz.summary.MDLSummary)
