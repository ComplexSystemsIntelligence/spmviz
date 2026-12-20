> Built-in sequential pattern miners and post-processing. PrefixSpan, CM-SPAM, SPAM, SPADE, GSP, top-k, closed/maximal/generator patterns, episodes, sequential rules.

Source: https://complexsystemsintelligence.github.io/spmviz/api/mining.html

# Mining algorithms

Built-in sequential pattern miners and post-processing.

PrefixSpan, CM-SPAM, SPAM, SPADE, GSP, top-k, closed/maximal/generator patterns, episodes, sequential rules.

## Classes

| [`EpisodeSet`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.EpisodeSet.html#spmviz.mining.EpisodeSet)(patterns, support[, sids, ...]) | Frequent episodes with WINEPI frequencies and minimal occurrences. |
|---|---|

## Functions

| [`closed_mask`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.closed_mask.html#spmviz.mining.closed_mask)(ps) | Boolean mask of the closed patterns of a pattern set. |
|---|---|
| [`cmspam`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.cmspam.html#spmviz.mining.cmspam)(db[, min_support, max_length, ...]) | Mine frequent sequential patterns with CM-SPAM (bitmaps + co-occurrence pruning). |
| [`generator_mask`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.generator_mask.html#spmviz.mining.generator_mask)(ps) | Boolean mask of the generator patterns of a pattern set. |
| [`gsp`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.gsp.html#spmviz.mining.gsp)(db[, min_support, max_length, ...]) | Mine frequent sequential patterns with GSP (Apriori-style, any constraint). |
| [`maximal_mask`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.maximal_mask.html#spmviz.mining.maximal_mask)(ps) | Boolean mask of the maximal patterns of a pattern set. |
| [`mine`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.mine.html#spmviz.mining.mine)(db[, min_support, algorithm, ...]) | Mine frequent sequential patterns. |
| [`mine_episodes`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.mine_episodes.html#spmviz.mining.mine_episodes)(data, window[, min_frequency, ...]) | Frequent serial or parallel episodes of one event stream. |
| [`prefixspan`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.prefixspan.html#spmviz.mining.prefixspan)(db[, min_support, max_length, ...]) | Mine frequent sequential patterns with PrefixSpan. |
| [`sequential_rules`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.sequential_rules.html#spmviz.mining.sequential_rules)(ps[, min_confidence, ...]) | Rules `antecedent⇒consequent` from every split of every pattern. |
| [`spade`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.spade.html#spmviz.mining.spade)(db[, min_support, max_length, min_length]) | Mine frequent sequential patterns with SPADE (vertical id-lists). |
| [`spam`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.spam.html#spmviz.mining.spam)(db[, min_support, max_length, ...]) | Mine frequent sequential patterns with SPAM (bitmaps, Apriori candidate pruning only). |
| [`topk`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.topk.html#spmviz.mining.topk)(db[, k, min_support]) | The `k` most frequent patterns (ties at the k-th support kept). |

## Constants

| [`ALGORITHMS`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.mining.ALGORITHMS.html#spmviz.mining.ALGORITHMS) |  |
|---|---|
