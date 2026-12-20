> Mine frequent sequential patterns. Relative (float in (0, 1]) or absolute (int) minimum support.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.mine.html

# spmviz.mining.mine

spmviz.mining.mine(*db*, *min_support=0.1*, *algorithm='auto'*, *max_length=None*, *min_length=1*, *min_gap=None*, *max_gap=None*, *max_span=None*, *gap_unit='index'*, *top_k=None*, *closed=False*, *maximal=False*, *generators=False*, ***backend_options*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/mining/api.html#mine)

Mine frequent sequential patterns.

Parameters:

**db**`SequenceDatabase` or [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of``sequences`

**min_support**[`float`](https://docs.python.org/3/builtins/functions.html#float) or [`int`](https://docs.python.org/3/builtins/functions.html#int)

Relative (float in (0, 1]) or absolute (int) minimum support.

**algorithm**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

`"auto"` (default: CM-SPAM, or PrefixSpan for top-k, span and time constraints), a built-in miner (`"prefixspan"`, `"cmspam"`, `"spam"`, `"spade"`, `"gsp"`) or an external back end (`"prefixspan-py"`, `"seq2pat"`, `"gsppy"`, `"spmf"`; see [`spmviz.backends`](https://complexsystemsintelligence.github.io/spmviz/api/backends.html#module-spmviz.backends)).

**max_length, min_length**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Bounds on the number of items.

**min_gap, max_gap, max_span, gap_unit**

Occurrence constraints; `max_gap=1` keeps adjacent elements only.

**top_k**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

The `top_k` most frequent patterns (PrefixSpan).

**closed, maximal, generators**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Keep only closed, maximal or generator patterns (post-processing).

****backend_options**

Passed to an external back end (e.g. `jar=` and `spmf_algorithm=` for SPMF).

Returns:

`PatternSet`

Examples

```
>>> import spmviz as sv
>>> db = sv.SequenceDatabase(["abcd", "abd", "acd", "bd"])
>>> ps = sv.mine(db, min_support=0.75)
>>> ps.labels()
['a', 'b', 'd', 'a → d', 'b → d']
>>> sv.mine(db, 0.5, closed=True).labels()
['d', 'a → d', 'b → d', 'a → b → d', 'a → c → d']

```
