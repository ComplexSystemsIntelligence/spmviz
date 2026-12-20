> Mine frequent sequential patterns with CM-SPAM (bitmaps + co-occurrence pruning). Gap constraints in index units (max_gap=1: adjacent elements).

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.cmspam.html

# spmviz.mining.cmspam

spmviz.mining.cmspam(*db*, *min_support=0.1*, *max_length=None*, *min_length=1*, *min_gap=None*, *max_gap=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/mining/spam.html#cmspam)

Mine frequent sequential patterns with CM-SPAM (bitmaps + co-occurrence pruning).

Parameters:

**db**`SequenceDatabase`

**min_support**[`float`](https://docs.python.org/3/builtins/functions.html#float) or [`int`](https://docs.python.org/3/builtins/functions.html#int)

**max_length, min_length**[`int`](https://docs.python.org/3/builtins/functions.html#int)

**min_gap, max_gap**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Gap constraints in index units (`max_gap=1`: adjacent elements).

Examples

```
>>> import spmviz as sv
>>> db = sv.SequenceDatabase(["abcb", "abbc", "bca"])
>>> cmspam(db, 2).support_of("b c")
3
>>> cmspam(db, 2, max_gap=1).support_of("a c")
Traceback (most recent call last):
...
KeyError: (('a',), ('c',))

```
