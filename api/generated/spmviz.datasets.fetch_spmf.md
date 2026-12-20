> Load a benchmark sequence database (downloaded once, then read from the cache). One of BIBLE, BMS1, BMS2, FIFA, KOSARAK10K, LEVIATHAN, MSNBC, SIGN, BIKE (case-insensitive).

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.datasets.fetch_spmf.html

# spmviz.datasets.fetch_spmf

spmviz.datasets.fetch_spmf(*name*, *data_home=None*, *labels=True*, *timeout=60.0*, *download=True*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/datasets/fetch.html#fetch_spmf)

Load a benchmark sequence database (downloaded once, then read from the cache).

Parameters:

**name**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

One of `BIBLE`, `BMS1`, `BMS2`, `FIFA`, `KOSARAK10K`, `LEVIATHAN`, `MSNBC`, `SIGN`, `BIKE` (case-insensitive).

**data_home**`path`, `optional`

Cache directory (default `~/spmviz_data` or `$SPMVIZ_DATA`).

**labels**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

For BIBLE and LEVIATHAN, also fetch the word list so that items print as words.

**download**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

If False, only read from the cache.

Returns:

`SequenceDatabase`

Utility annotations of mirror files (`item[utility]`) are dropped.

## Examples using `spmviz.datasets.fetch_spmf`

!

[Benchmark databases of sequential pattern mining](https://complexsystemsintelligence.github.io/spmviz/auto_examples/07_applications/plot_01_benchmarks.html)

Benchmark databases of sequential pattern mining
