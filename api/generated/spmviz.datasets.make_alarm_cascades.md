> Alarm floods made of interleaved cascades of parallel sub-processes. Four sub-processes (feed pump, reactor cooling, compressor, separator) each raise a characteristic cascade of alarms followed by an operator action.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.datasets.make_alarm_cascades.html

# spmviz.datasets.make_alarm_cascades

spmviz.datasets.make_alarm_cascades(*n_sequences=600*, *n_noise=12*, *p_second=0.35*, *p_drop=0.1*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/datasets/generators.html#make_alarm_cascades)

Alarm floods made of interleaved cascades of parallel sub-processes.

Four sub-processes (feed pump, reactor cooling, compressor, separator) each raise a characteristic cascade of alarms followed by an operator action. A trace contains one cascade, sometimes a second one *interleaved* with the first (parallel processes without labels, the setting that motivated the NBVFS-TM map), a few nuisance alarms, and occasionally a missing alarm. `attributes["scenario"]` lists the sub-processes of each trace; timestamps are seconds.

## Examples using `spmviz.datasets.make_alarm_cascades`

!

[NBVFS-TM: transaction-based MDS map](https://complexsystemsintelligence.github.io/spmviz/auto_examples/02_nbvfs/plot_03_transaction_mds.html)

NBVFS-TM: transaction-based MDS map

!

[Beyond the paper: fused similarities and pattern communities](https://complexsystemsintelligence.github.io/spmviz/auto_examples/02_nbvfs/plot_05_fused_similarity.html)

Beyond the paper: fused similarities and pattern communities

!

[Matrices of a pattern set](https://complexsystemsintelligence.github.io/spmviz/auto_examples/05_maps/plot_01_incidence_similarity.html)

Matrices of a pattern set

!

[Sequential rules as a grouped matrix](https://complexsystemsintelligence.github.io/spmviz/auto_examples/05_maps/plot_02_rules_matrix.html)

Sequential rules as a grouped matrix

!

[Pattern landscapes](https://complexsystemsintelligence.github.io/spmviz/auto_examples/05_maps/plot_04_landscape.html)

Pattern landscapes

!

[Sequence index plots with pattern occurrences](https://complexsystemsintelligence.github.io/spmviz/auto_examples/06_sequences/plot_01_index_plot.html)

Sequence index plots with pattern occurrences

!

[Dotted chart of alarm floods](https://complexsystemsintelligence.github.io/spmviz/auto_examples/06_sequences/plot_03_dotted_chart.html)

Dotted chart of alarm floods
