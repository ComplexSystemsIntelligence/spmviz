> Alarm and operator-action log of an industrial hydrofluoric-acid alkylation plant.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.datasets.load_alarm_log.html

# spmviz.datasets.load_alarm_log

spmviz.datasets.load_alarm_log(*as_frame=False*, *times=True*, *labels=True*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/datasets/_bundled.html#load_alarm_log)

Alarm and operator-action log of an industrial hydrofluoric-acid alkylation plant.

The anonymized log of Bántay & Abonyi (2024), from the repository of the NbVFS paper: 28,536 events in 3,956 traces (event chains separated by quiet periods), September–December 2020. Event codes 100–499 are alarms, codes above 1000 operator actions; with `labels=True` they print as `A300` and `O1198`.

Parameters:

**as_frame**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Return the event table (columns `trace`, `tag`, `kind`, `timestamp`, `event`) instead of a database.

**times**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Keep the timestamps (seconds) in the database.

**labels**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Returns:

`SequenceDatabase` or [`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)

## Examples using `spmviz.datasets.load_alarm_log`

!

[The industrial alarm log of the paper](https://complexsystemsintelligence.github.io/spmviz/auto_examples/02_nbvfs/plot_04_alarm_log.html)

The industrial alarm log of the paper

!

[Episodes in one long alarm stream](https://complexsystemsintelligence.github.io/spmviz/auto_examples/06_sequences/plot_06_episodes.html)

Episodes in one long alarm stream

!

[Case study: early warning in alarm management](https://complexsystemsintelligence.github.io/spmviz/auto_examples/07_applications/plot_03_alarm_early_warning.html)

Case study: early warning in alarm management
