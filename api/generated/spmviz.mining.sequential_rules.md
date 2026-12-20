> Rules antecedent ⇒ consequent from every split of every pattern. Largest number of itemsets in the antecedent. Pattern format of the text columns.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.sequential_rules.html

# spmviz.mining.sequential_rules

spmviz.mining.sequential_rules(*ps*, *min_confidence=0.0*, *max_antecedent=None*, *min_lift=None*, *style='arrow'*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/mining/rules.html#sequential_rules)

Rules `antecedent⇒consequent` from every split of every pattern.

Parameters:

**ps**`PatternSet`

**min_confidence**[`float`](https://docs.python.org/3/builtins/functions.html#float)

**max_antecedent**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Largest number of itemsets in the antecedent.

**min_lift**[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

**style**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Pattern format of the text columns.

Returns:

[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)

Columns `antecedent`, `consequent`, `rule`, `support`, `rel_support`, `confidence`, `lift`, `antecedent_support`, `consequent_support`, `pattern_index`; sorted by confidence then support.
