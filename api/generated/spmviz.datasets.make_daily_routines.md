> Morning-to-evening routines of three personas: early birds, commuters and remote workers. A small, easy-to-read example: about a dozen everyday activities, a few typical orders and some noise. Timestamps are hours of the day;

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.datasets.make_daily_routines.html

# spmviz.datasets.make_daily_routines

spmviz.datasets.make_daily_routines(*n_sequences=300*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/datasets/generators.html#make_daily_routines)

Morning-to-evening routines of three personas: early birds, commuters and remote workers.

A small, easy-to-read example: about a dozen everyday activities, a few typical orders and some noise. Timestamps are hours of the day; the persona is stored in `attributes["persona"]`.

Examples

```
>>> db = make_daily_routines(50, random_state=1)
>>> db.n_sequences, "wake up" in db.alphabet
(50, True)

```

## Examples using `spmviz.datasets.make_daily_routines`

!

[An everyday example: daily routines](https://complexsystemsintelligence.github.io/spmviz/auto_examples/01_basics/plot_02_daily_routines.html)

An everyday example: daily routines

!

[Gaps, spans and time windows](https://complexsystemsintelligence.github.io/spmviz/auto_examples/01_basics/plot_04_constraints.html)

Gaps, spans and time windows

!

[Time-aware icicles (LifeFlow)](https://complexsystemsintelligence.github.io/spmviz/auto_examples/03_trees/plot_05_lifeflow_icicle.html)

Time-aware icicles (LifeFlow)

!

[Chord diagram of everyday transitions](https://complexsystemsintelligence.github.io/spmviz/auto_examples/04_flows/plot_03_chord.html)

Chord diagram of everyday transitions

!

[How support splits when sequences grow](https://complexsystemsintelligence.github.io/spmviz/auto_examples/04_flows/plot_04_growth_sankey.html)

How support splits when sequences grow

!

[Pattern-induced higher-order networks: when history matters](https://complexsystemsintelligence.github.io/spmviz/auto_examples/04_flows/plot_05_higher_order_network.html)

Pattern-induced higher-order networks: when history matters

!

[Lattices and UpSet plots](https://complexsystemsintelligence.github.io/spmviz/auto_examples/05_maps/plot_05_lattice_upset.html)

Lattices and UpSet plots

!

[Chronograms and sequence frequency plots](https://complexsystemsintelligence.github.io/spmviz/auto_examples/06_sequences/plot_02_chronogram_frequency.html)

Chronograms and sequence frequency plots

!

[A summary in a few patterns: MDL](https://complexsystemsintelligence.github.io/spmviz/auto_examples/06_sequences/plot_07_mdl_summary.html)

A summary in a few patterns: MDL
