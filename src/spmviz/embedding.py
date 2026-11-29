"""Two-dimensional maps of patterns: MDS, similarity fusion and landscapes.

* Classical (Torgerson) MDS and metric MDS by SMACOF (de Leeuw, 1977; Borg &
  Groenen, 2005), the projections of the NBVFS-CM and NBVFS-TM maps.
* Similarity network fusion (Wang et al., 2014, Nature Methods 11, 333–337)
  combines several pattern similarities (confidence, transactions, content).
* Weighted kernel density landscapes turn a map into a terrain whose peaks are
  dense families of frequent patterns.
"""

from __future__ import annotations

import numpy as np
from scipy.linalg import orthogonal_procrustes

__all__ = ["align", "classical_mds", "fuse_similarities", "landscape", "mds", "smacof", "snf"]


def _check(D: np.ndarray) -> np.ndarray:
    D = np.asarray(D, dtype=float)
    if D.ndim != 2 or D.shape[0] != D.shape[1]:
        raise ValueError("a square dissimilarity matrix is needed")
    D = (D + D.T) / 2
    np.fill_diagonal(D, 0.0)
    return D


def classical_mds(D: np.ndarray, n_components: int = 2) -> np.ndarray:
    """Classical (Torgerson–Gower) scaling of a dissimilarity matrix."""
    D = _check(D)
    N = D.shape[0]
    J = np.eye(N) - np.ones((N, N)) / N
    B = -0.5 * J @ (D**2) @ J
    w, V = np.linalg.eigh(B)
    order = np.argsort(w)[::-1][:n_components]
    w, V = np.clip(w[order], 0, None), V[:, order]
    Y = V * np.sqrt(w)
    # deterministic signs
    for k in range(Y.shape[1]):
        j = np.argmax(np.abs(Y[:, k]))
        if Y[j, k] < 0:
            Y[:, k] *= -1
    return Y


def smacof(D: np.ndarray, n_components: int = 2, init: np.ndarray | None = None, max_iter: int = 500,
           eps: float = 1e-7, weights: np.ndarray | None = None) -> tuple[np.ndarray, float]:
    """Metric MDS by majorization (SMACOF).

    Parameters
    ----------
    D : array (N, N)
        Dissimilarities.
    init : array (N, n_components), optional
        Start configuration; classical MDS by default (deterministic).
    weights : array (N, N), optional
        Nonnegative weights of the residuals.

    Returns
    -------
    Y : array (N, n_components)
    stress : float
        Normalized stress-1, :math:`\\sqrt{\\sum (d_{ij}-\\delta_{ij})^2/\\sum \\delta_{ij}^2}`.
    """
    D = _check(D)
    N = D.shape[0]
    if N == 1:
        return np.zeros((1, n_components)), 0.0
    W = np.ones((N, N)) if weights is None else np.asarray(weights, dtype=float)
    np.fill_diagonal(W, 0.0)
    Y = classical_mds(D, n_components) if init is None else np.asarray(init, dtype=float).copy()
    if not np.any(Y):
        Y = np.random.default_rng(0).normal(size=(N, n_components)) * 1e-3
    if weights is None:
        # closed form of the Moore-Penrose inverse of V = N I - 1 1^T (no SVD: robust on every BLAS)
        Vp = (np.eye(N) - np.ones((N, N)) / N) / N
    else:
        V = -W.copy()
        np.fill_diagonal(V, W.sum(1))
        ones = np.ones((N, N))
        # V is singular along the 1 vector; inv(V + 1 1^T) - 1 1^T / N^2 is its pseudo-inverse
        Vp = np.linalg.inv(V + ones) - ones / N**2
    denom = (W * D**2).sum() / 2

    def stress_of(Y):
        d = np.sqrt(((Y[:, None, :] - Y[None, :, :]) ** 2).sum(-1))
        return (W * (d - D) ** 2).sum() / 2, d

    Y = Y - Y.mean(0)
    s_old, d = stress_of(Y)
    for _ in range(max_iter):
        with np.errstate(divide="ignore", invalid="ignore"):
            R = np.where(d > 1e-12, W * D / d, 0.0)
        B = -R
        np.fill_diagonal(B, R.sum(1))
        Y_new = Vp @ B @ Y
        Y_new -= Y_new.mean(0)
        s, d_new = stress_of(Y_new)
        if not np.isfinite(s) or s > s_old * (1 + 1e-9):
            break  # majorization never increases the stress; keep the last good configuration
        Y, d = Y_new, d_new
        done = s_old - s < eps * max(s_old, 1e-12)
        s_old = s
        if done:
            break
    return Y, float(np.sqrt(s_old / denom)) if denom > 0 else 0.0


def mds(D: np.ndarray, method: str = "smacof", n_components: int = 2, **kw) -> tuple[np.ndarray, float]:
    """Embed a dissimilarity matrix; returns ``(Y, stress)``.

    ``method="smacof"`` (metric MDS, default), ``"classical"``, ``"sklearn"``
    (:class:`sklearn.manifold.MDS`, random restarts) or ``"umap"``/``"tsne"``
    for neighbourhood embeddings of large pattern sets (optional packages).
    """
    D = _check(D)
    if method == "classical":
        Y = classical_mds(D, n_components)
        d = np.sqrt(((Y[:, None] - Y[None]) ** 2).sum(-1))
        s = np.sqrt(((d - D) ** 2).sum() / max((D**2).sum(), 1e-12))
        return Y, float(s)
    if method == "smacof":
        return smacof(D, n_components, **kw)
    if method == "sklearn":
        from sklearn.manifold import MDS

        m = MDS(n_components=n_components, dissimilarity="precomputed", random_state=kw.get("random_state", 0),
                normalized_stress="auto", n_init=4)
        Y = m.fit_transform(D)
        return Y, float(m.stress_)
    if method == "tsne":
        from sklearn.manifold import TSNE

        perp = min(30.0, max(2.0, (D.shape[0] - 1) / 3))
        Y = TSNE(n_components, metric="precomputed", init="random", perplexity=perp,
                 random_state=kw.get("random_state", 0)).fit_transform(D)
        return Y, float("nan")
    if method == "umap":
        import umap  # optional

        Y = umap.UMAP(n_components=n_components, metric="precomputed", random_state=kw.get("random_state", 0)).fit_transform(D)
        return np.asarray(Y), float("nan")
    raise ValueError(f"unknown method {method!r}")


def align(Y: np.ndarray, reference: np.ndarray) -> np.ndarray:
    """Rotate/reflect and center ``Y`` to best match ``reference`` (orthogonal Procrustes)."""
    Yc = Y - Y.mean(0)
    Rc = reference - reference.mean(0)
    R, _ = orthogonal_procrustes(Yc, Rc)
    return Yc @ R + reference.mean(0)


# ---------------------------------------------------------------------------
# similarity fusion
# ---------------------------------------------------------------------------
def _normalize(W: np.ndarray) -> np.ndarray:
    W = W.copy()
    np.fill_diagonal(W, 0.0)
    rs = W.sum(1, keepdims=True)
    rs[rs == 0] = 1.0
    P = W / (2 * rs)
    np.fill_diagonal(P, 0.5)
    return P


def _knn_kernel(W: np.ndarray, k: int) -> np.ndarray:
    N = W.shape[0]
    S = np.zeros_like(W)
    for i in range(N):
        row = W[i].copy()
        row[i] = -np.inf
        nb = np.argsort(-row)[:k]
        tot = W[i, nb].sum()
        if tot > 0:
            S[i, nb] = W[i, nb] / tot
    return S


def snf(similarities: list[np.ndarray], knn: int = 10, iterations: int = 20) -> np.ndarray:
    """Similarity network fusion of several similarity matrices (values in [0, 1]).

    Each network is diffused through the others with its own k-nearest-neighbour
    kernel; the fused similarity is rescaled to [0, 1] with ones on the diagonal.
    """
    mats = [np.asarray(S, dtype=float) for S in similarities]
    N = mats[0].shape[0]
    k = max(1, min(knn, N - 1))
    P = [_normalize(S) for S in mats]
    K = [_knn_kernel(S, k) for S in mats]
    m = len(mats)
    for _ in range(iterations):
        newP = []
        for v in range(m):
            others = sum(P[u] for u in range(m) if u != v) / max(m - 1, 1) if m > 1 else P[v]
            Q = K[v] @ others @ K[v].T
            newP.append(_normalize((Q + Q.T) / 2))
        P = newP
    F = sum(P) / m
    F = (F + F.T) / 2
    np.fill_diagonal(F, 0.0)
    mx = F.max()
    F = F / mx if mx > 0 else F
    np.fill_diagonal(F, 1.0)
    return F


def fuse_similarities(similarities: list[np.ndarray], weights=None, method: str = "mean", **kw) -> np.ndarray:
    """Combine pattern similarities: weighted ``"mean"``, ``"min"``, ``"max"``, ``"product"`` or ``"snf"``."""
    mats = [np.asarray(S, dtype=float) for S in similarities]
    if method == "snf":
        return snf(mats, **kw)
    w = np.ones(len(mats)) if weights is None else np.asarray(weights, dtype=float)
    w = w / w.sum()
    if method == "mean":
        return sum(wi * S for wi, S in zip(w, mats, strict=True))
    if method == "min":
        return np.minimum.reduce(mats)
    if method == "max":
        return np.maximum.reduce(mats)
    if method == "product":
        return np.prod([S ** wi for wi, S in zip(w, mats, strict=True)], axis=0)
    raise ValueError(f"unknown method {method!r}")


# ---------------------------------------------------------------------------
# landscapes
# ---------------------------------------------------------------------------
def landscape(Y: np.ndarray, weights=None, grid: int = 160, bandwidth: float | None = None, pad: float = 0.15):
    """Weighted Gaussian kernel density of a 2-D map.

    Returns ``(X, Yg, Z)`` grid arrays for ``contourf``; ``weights`` are usually
    the supports of the patterns, so peaks are families of frequent patterns.
    """
    from scipy.stats import gaussian_kde

    Y = np.asarray(Y, dtype=float)
    w = None if weights is None else np.asarray(weights, dtype=float)
    lo, hi = Y.min(0), Y.max(0)
    rng = np.maximum(hi - lo, 1e-9)
    lo, hi = lo - pad * rng, hi + pad * rng
    gx, gy = np.meshgrid(np.linspace(lo[0], hi[0], grid), np.linspace(lo[1], hi[1], grid))
    jitter = np.random.default_rng(0).normal(scale=1e-9 * rng.max(), size=Y.shape)
    kde = gaussian_kde((Y + jitter).T, weights=w, bw_method=bandwidth)
    Z = kde(np.vstack([gx.ravel(), gy.ravel()])).reshape(gx.shape)
    return gx, gy, Z
