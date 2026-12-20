> Support of every pattern in two or more groups of sequences. An attribute column of the database or one label per sequence. Group compared with all others (two-group statistics); default the first label.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.contrast.html

# spmviz.measures.contrast

spmviz.measures.contrast(*ps*, *groups*, *positive=None*, *pseudocount=0.5*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/measures.html#contrast)

Support of every pattern in two or more groups of sequences.

Parameters:

**ps**`PatternSet`

**groups**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str) or [array_like](https://numpy.org/doc/stable/glossary.html#term-array_like)

An attribute column of the database or one label per sequence.

**positive**`label`, `optional`

Group compared with all others (two-group statistics); default the first label.

**pseudocount**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Added to the counts of the log-ratio so that it stays finite.

Returns:

[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)

Relative support per group (`supp[<label>]`), `diff` and `log2_ratio` of the positive group against the rest, `growth_rate` (Dong & Li, 1999) and the p-value of Fisher’s exact test (two-sided).

## Examples using `spmviz.measures.contrast`

!

[Comparing two groups: contrast sunburst](https://complexsystemsintelligence.github.io/spmviz/auto_examples/03_trees/plot_04_contrast_tree.html)

Comparing two groups: contrast sunburst
