> Frequent episodes with WINEPI frequencies and minimal occurrences. WINEPI frequency: fraction of the windows of width window that contain the episode.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.EpisodeSet.html

# spmviz.mining.EpisodeSet

classspmviz.mining.EpisodeSet(*patterns*, *support*, *sids=None*, *n_sequences=None*, *db=None*, *params=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/mining/episodes.html#EpisodeSet)

Bases: [`PatternSet`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.patterns.PatternSet.html#spmviz.patterns.PatternSet)

Frequent episodes with WINEPI frequencies and minimal occurrences.

Attributes:

**frequency**[`numpy.ndarray`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

WINEPI frequency: fraction of the windows of width `window` that contain the episode.

**occurrences**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`numpy.ndarray`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Minimal occurrences `(t_start,t_end)` of every serial episode (empty for parallel ones).

**window**[`float`](https://docs.python.org/3/builtins/functions.html#float)

**kind**{“serial”, “parallel”}

propertysids

Supporting sequence indices of every pattern (computed from `db` if missing).

subset(*idx*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/mining/episodes.html#EpisodeSet.subset)

A new pattern set with the selected patterns (order kept).

to_frame(*style='arrow'*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/mining/episodes.html#EpisodeSet.to_frame)

One row per pattern: label, support, relative support, length, confidences, parent.
