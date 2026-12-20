> Frequent serial or parallel episodes of one event stream. The event stream; elements may be itemsets (simultaneous events). Window width w (time units of times; event index units by default).

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.mine_episodes.html

# spmviz.mining.mine_episodes

spmviz.mining.mine_episodes(*data*, *window*, *min_frequency=None*, *min_count=None*, *kind='serial'*, *times=None*, *max_length=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/mining/episodes.html#mine_episodes)

Frequent serial or parallel episodes of one event stream.

Parameters:

**data**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of``items` or `SequenceDatabase``with``one`[sequence](https://docs.python.org/3/glossary.html#term-sequence)

The event stream; elements may be itemsets (simultaneous events).

**window**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Window width $w$ (time units of `times`; event index units by default).

**min_frequency**[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

WINEPI threshold on the fraction of windows containing the episode.

**min_count**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

MINEPI threshold on the number of minimal occurrences of width below `window` (serial episodes only). Give one of the two thresholds.

**kind**{“serial”, “parallel”}

**times**[array_like](https://numpy.org/doc/stable/glossary.html#term-array_like), `optional`

Timestamps of the elements of `data`.

**max_length**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Returns:

[`EpisodeSet`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.EpisodeSet.html#spmviz.mining.EpisodeSet)

Examples

```
>>> ep = mine_episodes(list("abcabcabd"), window=3, min_frequency=0.2)
>>> round(float(ep.frequency[ep.index_of("a b")]), 3)
0.545

```
