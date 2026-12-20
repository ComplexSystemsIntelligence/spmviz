> Most likely next events after an observed partial sequence. With a pattern set, the extensions of the matched context are ranked by confidence;

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.predict.predict_next.html

# spmviz.predict.predict_next

spmviz.predict.predict_next(*source*, *observed*, *k=5*, *min_support=2*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/predict.html#predict_next)

Most likely next events after an observed partial sequence.

Parameters:

**source**`PatternSet` or `SequenceDatabase`

With a pattern set, the extensions of the matched context are ranked by confidence; with a database, the empirical continuation of the longest suffix seen at least `min_support` times is used (end of sequence included).

**observed**`pattern`

The events seen so far.

**k**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Returns:

[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)

Columns `next`, `probability` (confidence), `support`, `context`.
