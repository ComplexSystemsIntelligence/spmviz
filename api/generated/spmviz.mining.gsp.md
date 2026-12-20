> Mine frequent sequential patterns with GSP (Apriori-style, any constraint).

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.gsp.html

# spmviz.mining.gsp

spmviz.mining.gsp(*db*, *min_support=0.1*, *max_length=None*, *min_length=1*, *min_gap=None*, *max_gap=None*, *max_span=None*, *gap_unit='index'*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/mining/gsp.html#gsp)

Mine frequent sequential patterns with GSP (Apriori-style, any constraint).

Examples

```
>>> import spmviz as sv
>>> db = sv.SequenceDatabase(["abc", "acb", "abd"])
>>> gsp(db, 2).support_of("a b")
3

```
