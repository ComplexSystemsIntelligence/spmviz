> Frequent sequential patterns with their supports and supporting sequences. Indices of the supporting sequences of each pattern. Size of the database (taken from db when given).

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.patterns.PatternSet.html

# spmviz.patterns.PatternSet

classspmviz.patterns.PatternSet(*patterns*, *support*, *sids=None*, *n_sequences=None*, *db=None*, *params=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Frequent sequential patterns with their supports and supporting sequences.

Parameters:

**patterns**[iterable](https://docs.python.org/3/glossary.html#term-iterable)`of``patterns`

**support**[array_like](https://numpy.org/doc/stable/glossary.html#term-array_like)`of`[`int`](https://docs.python.org/3/builtins/functions.html#int)

Absolute supports $\sigma(\varphi)$.

**sids**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[array_like](https://numpy.org/doc/stable/glossary.html#term-array_like), `optional`

Indices of the supporting sequences of each pattern.

**n_sequences**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Size of the database (taken from `db` when given).

**db**`SequenceDatabase`, `optional`

The mined database; needed by analyses that look at the raw sequences.

**params**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict), `optional`

Parameters of the mining run (algorithm, thresholds, constraints).

Examples

```
>>> import spmviz as sv
>>> db = sv.SequenceDatabase(["abc", "abd", "acd", "bcd"])
>>> ps = sv.mine(db, min_support=0.5)
>>> len(ps), ps.support_of("a c")
(10, 2)

```

added_items()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.added_items)

The item added to the parent (the last item).

children(*i=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.children)

Children (one-item extensions) of pattern `i`, or the full list of lists.

closed()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.closed)

Closed patterns (no super-pattern with the same support).

confidence()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.confidence)

Extension confidence $c(\varphi)=\sigma(\varphi)/\sigma(\pi(\varphi))$ (1 for single items).

cum_confidence()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.cum_confidence)

Cumulative confidence $\sigma(\varphi)/\sigma(\langle y_1\rangle)$.

filter(*min_support=None*, *min_length=None*, *max_length=None*, *starts_with=None*, *ends_with=None*, *contains=None*, *min_confidence=None*, *mask=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.filter)

Select patterns by support, length, first/last item, contained items or confidence.

`starts_with`/`ends_with`/`contains` take an item or a list of items (for `contains` a pattern, matched as a subpattern).

generators()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.generators)

Generator patterns (no sub-pattern with the same support).

incidence(*sparse=True*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.incidence)

Pattern–sequence incidence matrix $\mathbf{T}$ (patterns in rows).

index_of(*p*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.index_of)

Position of a pattern in the set (`KeyError` if absent).

labels(*style='arrow'*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.labels)

Text labels of all patterns (`style` as in `spmviz.format_pattern()`).

last_items()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.last_items)

Last item of every pattern.

maximal()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.maximal)

Maximal patterns (no frequent super-pattern).

measures(***kwargs*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.measures)

All pattern measures (see [`spmviz.measures.pattern_measures()`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.pattern_measures.html#spmviz.measures.pattern_measures)).

parents()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.parents)

Index of the parent $\pi(\varphi)$ of every pattern (-1 for single items or absent parents).

prefix_closure()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.prefix_closure)

Add the missing prefixes of every pattern (supports from the database).

roots()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.roots)

Patterns without a parent in the set (the frequent single items when prefix-closed).

rules(*min_confidence=0.0*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.rules)

Sequential rules `prefix⇒suffix` (see [`spmviz.mining.sequential_rules()`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.sequential_rules.html#spmviz.mining.sequential_rules)).

propertysids

Supporting sequence indices of every pattern (computed from `db` if missing).

sort(*by='support'*, *ascending=False*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.sort)

Sorted copy; `by` is `"support"`, `"length"`, `"confidence"`, `"pattern"` or a measure.

start_items()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.start_items)

First item of every pattern.

subset(*idx*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.subset)

A new pattern set with the selected patterns (order kept).

support_of(*p*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.support_of)

Support of a pattern of the set.

to_frame(*style='arrow'*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.to_frame)

One row per pattern: label, support, relative support, length, confidences, parent.

to_networkx(*kind='extension'*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.to_networkx)

A networkx graph of the pattern set: `"extension"`, `"lattice"` or `"similarity"`.

top(*n=20*, *by='support'*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.top)

The `n` best patterns by a measure.

write(*path*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/patterns.html#PatternSet.write)

Write the pattern set (format from the extension: .csv, .json, .txt (SPMF), .xlsx).
