> Normalize a pattern given as tuple of tuples, list or string. (("a",), ("b", "c")), ["a", ["b", "c"]], "a (b c)", arrow notation "a -> b -> (c, d)" (items between arrows may contain spaces) or SPMF notation "1 -1 2 3 -1".

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.as_pattern.html

# spmviz.data.as_pattern

spmviz.data.as_pattern(*p*, *alphabet=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#as_pattern)

Normalize a pattern given as tuple of tuples, list or string.

Parameters:

**p**[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple), [`list`](https://docs.python.org/3/builtins/stdtypes.html#list) or [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

`(("a",),("b","c"))`, `["a",["b","c"]]`, `"a(bc)"`, arrow notation `"a->b->(c,d)"` (items between arrows may contain spaces) or SPMF notation `"1-123-1"`. Without arrows, whitespace separates items.

**alphabet**`mapping`, `optional`

Maps the string form of the items of a database to the items themselves, so that `"12"` resolves to integer items. `SequenceDatabase.pattern` passes its own alphabet.

Returns:

[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)`of`[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)

The pattern in canonical form (items of an itemset in natural order).

Examples

```
>>> as_pattern("a (c b) d")
(('a',), ('b', 'c'), ('d',))
>>> as_pattern(["x", "y"])
(('x',), ('y',))
>>> as_pattern("wake up -> coffee -> (tv, read)")
(('wake up',), ('coffee',), ('read', 'tv'))

```
