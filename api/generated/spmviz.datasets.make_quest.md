> IBM Quest-style synthetic sequences of itemsets (Agrawal & Srikant, 1995). A pool of potentially frequent sequences is drawn with exponential weights;

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.datasets.make_quest.html

# spmviz.datasets.make_quest

spmviz.datasets.make_quest(*n_sequences=1000*, *n_items=200*, *avg_elements=8.0*, *avg_itemset=2.0*, *n_patterns=40*, *avg_pattern=4.0*, *corruption=0.25*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/datasets/generators.html#make_quest)

IBM Quest-style synthetic sequences of itemsets (Agrawal & Srikant, 1995).

A pool of potentially frequent sequences is drawn with exponential weights; every customer sequence is filled with corrupted copies of pool sequences (items dropped with probability `corruption`) and random items, until its Poisson length (number of elements) is reached.

## Examples using `spmviz.datasets.make_quest`

!

[Benchmark databases of sequential pattern mining](https://complexsystemsintelligence.github.io/spmviz/auto_examples/07_applications/plot_01_benchmarks.html)

Benchmark databases of sequential pattern mining
