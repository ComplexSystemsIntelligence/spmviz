> The four-sequence example database of the PrefixSpan paper (Pei et al., 2001/2004).

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.datasets.load_prefixspan_example.html

# spmviz.datasets.load_prefixspan_example

spmviz.datasets.load_prefixspan_example()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/datasets/_bundled.html#load_prefixspan_example)

The four-sequence example database of the PrefixSpan paper (Pei et al., 2001/2004).

`<a(abc)(ac)d(cf)>`, `<(ad)c(bc)(ae)>`, `<(ef)(ab)(df)cb>`, `<eg(af)cbc>` — the standard textbook example of sequences of itemsets (also the `contextPrefixSpan` file of SPMF).

Examples

```
>>> db = load_prefixspan_example()
>>> db.support("a (b c)"), db.support("(a b) c")
(2, 2)

```

## Examples using `spmviz.datasets.load_prefixspan_example`

!

[First steps: four sequences of the PrefixSpan paper](https://complexsystemsintelligence.github.io/spmviz/auto_examples/01_basics/plot_01_first_steps.html)

First steps: four sequences of the PrefixSpan paper
