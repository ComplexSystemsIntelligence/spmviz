> Metric MDS by majorization (SMACOF). Start configuration; classical MDS by default (deterministic). Nonnegative weights of the residuals. Normalized stress-1, sqrtΣ (d_ij-δ_ij)^2/Σ δ_ij^2.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.embedding.smacof.html

# spmviz.embedding.smacof

spmviz.embedding.smacof(*D*, *n_components=2*, *init=None*, *max_iter=500*, *eps=1e-07*, *weights=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/embedding.html#smacof)

Metric MDS by majorization (SMACOF).

Parameters:

**D**[`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) (`N`, `N`)

Dissimilarities.

**init**[`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) (`N`, `n_components`), `optional`

Start configuration; classical MDS by default (deterministic).

**weights**[`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) (`N`, `N`), `optional`

Nonnegative weights of the residuals.

Returns:

**Y**[`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) (`N`, `n_components`)

**stress**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Normalized stress-1, $\sqrt{\sum (d_{ij}-\delta_{ij})^2/\sum \delta_{ij}^2}$.
