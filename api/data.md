> Sequence databases, sequential patterns and containment. A sequence is an ordered list of non-empty itemsets (elements); most event logs have exactly one item per element.

Source: https://complexsystemsintelligence.github.io/spmviz/api/data.html

# Sequence databases and patterns

Sequence databases, sequential patterns and containment.

A *sequence* is an ordered list of non-empty itemsets (elements); most event logs have exactly one item per element. A *pattern* has the same structure and is written as a tuple of tuples: `(("a",),("b","c"))` is the pattern $\langle a\,(bc)\rangle$. Every public function of the package also accepts patterns as strings (`"abc"`, `"a(bc)"`, `"a->b"`) or lists.

SequenceDatabase, pattern parsing and formatting, containment under gap, span and time constraints.

## Classes

| [`Constraints`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.Constraints.html#spmviz.data.Constraints)([min_gap, max_gap, max_span, ...]) | Gap and span constraints of an occurrence. |
|---|---|
| [`SequenceDatabase`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.SequenceDatabase.html#spmviz.data.SequenceDatabase)(sequences[, times, ids, ...]) | A database of sequences of itemsets with optional timestamps and attributes. |

## Functions

| [`as_pattern`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.as_pattern.html#spmviz.data.as_pattern)(p[, alphabet]) | Normalize a pattern given as tuple of tuples, list or string. |
|---|---|
| [`contains`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.contains.html#spmviz.data.contains)(sequence, pattern[, constraints, times]) | Whether a sequence contains a pattern under the given constraints. |
| [`find_occurrence`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.find_occurrence.html#spmviz.data.find_occurrence)(sequence, pattern[, ...]) | Element indices of the earliest-ending occurrence of a pattern, or `None`. |
| [`format_pattern`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.format_pattern.html#spmviz.data.format_pattern)(p[, style, labels]) | Format a pattern as text. |
| [`is_subpattern`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.is_subpattern.html#spmviz.data.is_subpattern)(p, q) | Whether pattern `p` is contained in pattern `q` (no gap constraints). |
| [`item_key`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.item_key.html#spmviz.data.item_key)(x) | Sort key giving a total order over mixed items: numbers first, then strings. |
| [`parent_pattern`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.parent_pattern.html#spmviz.data.parent_pattern)(p) | The pattern with its last item removed (the empty tuple for single items). |
| [`pattern_items`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.pattern_items.html#spmviz.data.pattern_items)(p) | Items of a pattern in order of appearance (with repetitions). |
| [`pattern_length`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.pattern_length.html#spmviz.data.pattern_length)(p) | Number of items of a pattern. |
