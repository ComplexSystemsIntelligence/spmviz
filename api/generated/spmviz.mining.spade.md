> Mine frequent sequential patterns with SPADE (vertical id-lists).

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.spade.html

# spmviz.mining.spade

spmviz.mining.spade(*db*, *min_support=0.1*, *max_length=None*, *min_length=1*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/mining/spade.html#spade)

Mine frequent sequential patterns with SPADE (vertical id-lists).

Examples

```
>>> import spmviz as sv
>>> db = sv.SequenceDatabase([["a", ("b", "c")], ["a", "b", "c"], [("b", "c"), "a"]])
>>> spade(db, 2).support_of("(b c)")
2

```
