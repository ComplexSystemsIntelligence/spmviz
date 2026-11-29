"""Shared palette and drawing helpers of the static visualizations."""

from __future__ import annotations

from collections.abc import Hashable, Iterable

import matplotlib.colors as mcolors
import numpy as np
from matplotlib import pyplot as plt

#: Okabe–Ito colour-blind-safe palette (without black), fixed assignment order.
OKABE_ITO = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#F0E442"]
#: extension for alphabets beyond seven items (muted, still distinguishable)
EXTRA = ["#1B9E9E", "#8C6BB1", "#B2742F", "#5A8F29", "#C2185B", "#3B6FB6", "#E07B91", "#6E7F80",
         "#9C7A00", "#2E8B57", "#A0522D", "#7B68EE", "#B8860B"]
CATEGORICAL = OKABE_ITO + EXTRA

BRAND = "#285780"
NAVY = "#14304A"
INK = "#1F2A36"
GRAY = "#8A96A3"
LIGHT = "#D9DEE4"
PAPER = "#F4F6F8"
OTHER = "#BFC7D0"

#: sequential colormap of the brand (light to navy), used for lengths and depths
BRAND_SEQ = mcolors.LinearSegmentedColormap.from_list("spmviz_seq", ["#CFE3F3", "#7FB2DA", BRAND, NAVY])
#: white-based sequential colormap for heatmaps (zero = white)
BRAND_HEAT = mcolors.LinearSegmentedColormap.from_list("spmviz_heat", ["#FFFFFF", "#CFE3F3", "#7FB2DA", BRAND, NAVY])
#: diverging colormap (vermilion – white – blue) for contrasts
DIVERGING = mcolors.LinearSegmentedColormap.from_list("spmviz_div", ["#D55E00", "#F3E6DC", "#FFFFFF", "#DCE7F2", "#0072B2"])
#: entropy colormap (green = predictable, vermilion = uncertain)
ENTROPY = mcolors.LinearSegmentedColormap.from_list("spmviz_entropy", ["#009E73", "#E9E4B8", "#D55E00"])


def ax_or_new(ax=None, figsize=(6.4, 4.8)):
    if ax is None:
        _, ax = plt.subplots(figsize=figsize)
    return ax


def despine(ax, keep=("left", "bottom")):
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(s in keep)
    return ax


def clean(ax, equal: bool = True):
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    if equal:
        ax.set_aspect("equal")
    return ax


def item_colors(items: Iterable[Hashable], top: int | None = None, order: Iterable | None = None) -> dict:
    """Stable item → color mapping.

    Items are colored in the given ``order`` (e.g. by decreasing frequency) with
    the Okabe–Ito colors first; with ``top`` only the first ``top`` items get a
    color and the rest are light gray.
    """
    seq = list(dict.fromkeys(order if order is not None else items))
    for it in items:
        if it not in seq:
            seq.append(it)
    out = {}
    for k, it in enumerate(seq):
        if top is not None and k >= top:
            out[it] = OTHER
        else:
            out[it] = CATEGORICAL[k % len(CATEGORICAL)]
    return out


def db_colors(db, top: int | None = 20, by_label: bool = True) -> dict:
    """Colors of the items of a database (most frequent first), keyed by label or item."""
    freq = db.item_support()
    keys = [db.label(i) for i in freq.index] if by_label else list(freq.index)
    return item_colors(keys, top=top)


def scale(values, lo: float, hi: float, vmin=None, vmax=None) -> np.ndarray:
    """Linear rescaling of ``values`` to ``[lo, hi]`` (constant input → midpoint)."""
    v = np.asarray(values, dtype=float)
    a = np.nanmin(v) if vmin is None else vmin
    b = np.nanmax(v) if vmax is None else vmax
    if not np.isfinite(a) or not np.isfinite(b) or b - a < 1e-12:
        return np.full(v.shape, (lo + hi) / 2)
    return lo + (np.clip(v, a, b) - a) / (b - a) * (hi - lo)


def text_color(bg) -> str:
    r, g, b = mcolors.to_rgb(bg)
    return INK if (0.299 * r + 0.587 * g + 0.114 * b) > 0.6 else "white"


def shorten(text: str, n: int = 28) -> str:
    return text if len(text) <= n else text[: n - 1] + "…"


def legend_patches(mapping: dict, ax, title=None, loc="upper left", bbox=(1.01, 1.0), ncol=1, fontsize=8, max_items=20):
    from matplotlib.patches import Patch

    items = list(mapping.items())[:max_items]
    handles = [Patch(facecolor=c, edgecolor="none", label=str(k)) for k, c in items]
    return ax.legend(handles=handles, title=title, loc=loc, bbox_to_anchor=bbox, frameon=False,
                     fontsize=fontsize, title_fontsize=fontsize, ncol=ncol)


def place_labels(ax, xy, texts, priority=None, max_labels: int = 25, min_dist: float = 0.045, fontsize: float = 7.0,
                 color: str = INK, offset=(4, 3), **kw) -> list:
    """Greedy, overlap-avoiding annotation of points.

    Points are labeled in decreasing ``priority``; a label is skipped when its
    anchor lies within ``min_dist`` (fraction of the larger axis range) of an
    already labeled point, or when its text box would overlap a placed box.
    Returns the indices that were labeled.
    """
    xy = np.asarray(xy, dtype=float)
    if len(xy) == 0:
        return []
    order = np.argsort(-np.asarray(priority, dtype=float)) if priority is not None else np.arange(len(xy))
    rng = np.ptp(xy, axis=0).max() if len(xy) > 1 else 1.0
    rng = rng if rng > 0 else 1.0
    finite = xy[np.all(np.isfinite(xy), axis=1)]
    cx = (finite[:, 0].min() + finite[:, 0].max()) / 2 if len(finite) else 0.0
    placed, boxes = [], []
    fig = ax.figure
    try:
        renderer = fig.canvas.get_renderer()
    except Exception:  # pragma: no cover - backends without a renderer
        renderer = None
    for k in order:
        if len(placed) >= max_labels:
            break
        if not np.all(np.isfinite(xy[k])):
            continue
        if any(np.hypot(*(xy[k] - xy[j])) < min_dist * rng for j in placed):
            continue
        right = xy[k, 0] > cx
        off = (-offset[0], offset[1]) if right else offset
        t = ax.annotate(texts[k], xy[k], xytext=off, textcoords="offset points", fontsize=fontsize, color=color,
                        ha="right" if right else "left", zorder=5, **kw)
        if renderer is not None:
            bb = t.get_window_extent(renderer).expanded(1.08, 1.45)
            if any(bb.overlaps(b) for b in boxes):
                t.remove()
                continue
            boxes.append(bb)
        placed.append(k)
    return placed
