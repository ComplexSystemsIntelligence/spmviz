> Gap and span constraints of an occurrence. Bounds on the distance of consecutive matched elements, g_min≤ j_k+1-j_k≤ g_max. In index units (default) max_gap=1 means adjacent elements (SPMF convention) and min_gap defaults to 1.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.Constraints.html

# spmviz.data.Constraints

classspmviz.data.Constraints(*min_gap=None*, *max_gap=None*, *max_span=None*, *gap_unit='index'*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#Constraints)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Gap and span constraints of an occurrence.

Parameters:

**min_gap, max_gap**[`int`](https://docs.python.org/3/builtins/functions.html#int) or [`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

Bounds on the distance of consecutive matched elements, $g_{\min}\le
j_{k+1}-j_k\le g_{\max}$. In index units (default) `max_gap=1` means adjacent elements (SPMF convention) and `min_gap` defaults to 1. In time units (`gap_unit="time"`) the bounds apply to timestamp differences and `min_gap` defaults to 0.

**max_span**[`int`](https://docs.python.org/3/builtins/functions.html#int) or [`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

Bound on $j_m-j_1$ (or $t_{j_m}-t_{j_1}$).

**gap_unit**{“index”, “time”}
