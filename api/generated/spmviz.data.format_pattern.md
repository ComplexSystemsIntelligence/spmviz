> Format a pattern as text. "arrow": a → b → (c, d); "ascii": a -> b -> (c,d); "angle": ⟨a b (cd)⟩; "compact": a b (c d); "spmf": 1 -1 2 -1; "underscore": a_b_c (notation of the NbVFS paper).

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.format_pattern.html

# spmviz.data.format_pattern

spmviz.data.format_pattern(*p*, *style='arrow'*, *labels=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#format_pattern)

Format a pattern as text.

Parameters:

**p**`pattern`

**style**{“arrow”, “ascii”, “angle”, “compact”, “spmf”, “underscore”}

`"arrow"`: `a→b→(c,d)`; `"ascii"`: `a->b->(c,d)`; `"angle"`: `⟨ab(cd)⟩`; `"compact"`: `ab(cd)`; `"spmf"`: `1-12-1`; `"underscore"`: `a_b_c` (notation of the NbVFS paper).

**labels**`mapping`, `optional`

Display names of the items.

Examples

```
>>> format_pattern((("a",), ("b", "c")))
'a → (b, c)'
>>> format_pattern((("a",), ("b", "c")), "angle")
'⟨a (bc)⟩'

```
