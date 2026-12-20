> Pattern measures, continuation distributions, contrasts and similarities. Interestingness measures of sequential patterns follow the survey of Fournier-Viger et al. (2017) and the leverage of Petitjean et al. (2016);

Source: https://complexsystemsintelligence.github.io/spmviz/api/measures.html

# Measures

Pattern measures, continuation distributions, contrasts and similarities.

Interestingness measures of sequential patterns follow the survey of Fournier-Viger et al. (2017) and the leverage of Petitjean et al. (2016); the continuation distribution $P(e\mid\varphi)$ is the empirical distribution of the element that follows the earliest occurrence of a pattern, the basis of next-event prediction (Bántay et al., 2023) and of higher-order networks (Xu, Wickramarathne & Chawla, 2016).

Interestingness measures, continuation distributions, contrasts, pattern similarities.

## Functions

| [`content_similarity`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.content_similarity.html#spmviz.measures.content_similarity)(ps[, measure]) | Similarity of the patterns themselves (their item strings). |
|---|---|
| [`continuation`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.continuation.html#spmviz.measures.continuation)(db, pattern[, constraints, ...]) | Distribution of the element that follows an occurrence of a pattern. |
| [`continuation_entropy`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.continuation_entropy.html#spmviz.measures.continuation_entropy)(db, pattern, **kw) | Entropy (bits) of the continuation distribution of a pattern. |
| [`continuation_table`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.continuation_table.html#spmviz.measures.continuation_table)(ps[, include_end, top]) | Continuation statistics of every pattern: entropy, normalized entropy, most likely next items. |
| [`contrast`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.contrast.html#spmviz.measures.contrast)(ps, groups[, positive, pseudocount]) | Support of every pattern in two or more groups of sequences. |
| [`entropy`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.entropy.html#spmviz.measures.entropy)(p) | Shannon entropy (bits) of a probability vector or a pandas Series. |
| [`pattern_counts`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.pattern_counts.html#spmviz.measures.pattern_counts)(db, min_supports[, algorithm]) | Number of all, closed and maximal patterns for a range of minimum supports. |
| [`pattern_measures`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.pattern_measures.html#spmviz.measures.pattern_measures)(ps[, continuation_entropy, ...]) | Interestingness measures of every pattern. |
| [`time_statistics`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.time_statistics.html#spmviz.measures.time_statistics)(ps) | Span and gaps of the earliest occurrence of every pattern in every supporting sequence. |
| [`transaction_similarity`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.transaction_similarity.html#spmviz.measures.transaction_similarity)(ps[, measure]) | Similarity of the supporting sequence sets of every pair of patterns. |

## Constants

| [`END`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.measures.END.html#spmviz.measures.END) | str(object='') -> str str(bytes_or_buffer[, encoding[, errors]]) -> str |
|---|---|
