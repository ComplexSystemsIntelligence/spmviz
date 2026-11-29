"""Sequence-level views: index plots, chronograms, frequency plots, dotted charts, logos, covers, arcs.

Representation plots of the social-science sequence analysis tradition
(TraMineR: Gabadinho et al., 2011; Brzinsky-Fay, 2014; Fasang & Liao, 2014), the
dotted chart of process mining (Song & van der Aalst, 2007), sequence logos of
bioinformatics (Schneider & Stephens, 1990), arc diagrams of repeated
subsequences (Wattenberg, 2002) and episode timelines (Jentner et al., 2017),
here combined with the mined patterns: occurrences are highlighted, sequences
sorted by the patterns they contain.
"""

from __future__ import annotations

from collections import Counter

import numpy as np
from matplotlib.patches import Rectangle

from ..data import find_occurrence, format_pattern
from ..measures import entropy
from ._style import (
    BRAND,
    INK,
    LIGHT,
    OTHER,
    ax_or_new,
    clean,
    db_colors,
    despine,
    item_colors,
    legend_patches,
    shorten,
    text_color,
)

__all__ = [
    "plot_arc_diagram",
    "plot_cover",
    "plot_dotted_chart",
    "plot_episode_timeline",
    "plot_gap_distribution",
    "plot_sequence_frequency",
    "plot_sequence_index",
    "plot_sequence_logo",
    "plot_state_distribution",
]


def _tok(db, e):
    return db.label(e[0]) if len(e) == 1 else "(" + ",".join(db.label(i) for i in e) + ")"


def plot_sequence_index(db, ax=None, max_sequences: int = 120, sort: str | None = "length", highlight=None,
                        max_length: int | None = 40, top: int = 14, title: str | None = None, **constraints):
    """Sequence index plot: one row per sequence, one colored cell per element.

    Parameters
    ----------
    sort : {"length", "pattern", "lexicographic", None}
        ``"pattern"`` puts the sequences containing ``highlight`` first.
    highlight : pattern or list of patterns, optional
        The earliest occurrence is marked by white dots joined by a dark line
        (one marker and line style per pattern).
    """
    pats = [] if highlight is None else ([db.pattern(highlight)] if not isinstance(highlight, list) else [db.pattern(h) for h in highlight])
    idx = list(range(len(db)))
    occ = {}
    for k in idx:
        t = db.times[k] if db.times is not None else None
        occ[k] = [find_occurrence(db[k], p, None, t, **constraints) for p in pats]
    if sort == "length":
        idx.sort(key=lambda k: -len(db[k]))
    elif sort == "pattern" and pats:
        idx.sort(key=lambda k: (-sum(o is not None for o in occ[k]), -len(db[k])))
    elif sort == "lexicographic":
        idx.sort(key=lambda k: [_tok(db, e) for e in db[k]])
    idx = idx[:max_sequences]
    cols = db_colors(db, top=top)
    ax = ax_or_new(ax, (9.0, max(3.0, 0.045 * len(idx) + 1.5)))
    styles = ["-", "--", ":", "-."]
    L = 0
    for r, k in enumerate(idx):
        s = db[k] if max_length is None else db[k][:max_length]
        L = max(L, len(s))
        for j, e in enumerate(s):
            ax.add_patch(Rectangle((j, r), 0.95, 0.85, fc=cols.get(_tok(db, e), OTHER), ec="none"))
        for pi, o in enumerate(occ[k]):
            if o is None:
                continue
            o = [j for j in o if max_length is None or j < max_length]
            if not o:
                continue
            xs = np.asarray(o) + 0.475
            ax.plot(xs, [r + 0.42] * len(xs), color=INK, lw=0.9, ls=styles[pi % 4], zorder=3)
            ax.scatter(xs, [r + 0.42] * len(xs), s=10 if len(idx) > 60 else 18, c="white", edgecolors=INK,
                       linewidths=0.8, marker="osD^"[pi % 4], zorder=4)
    ax.set_xlim(0, max(L, 1))
    ax.set_ylim(len(idx), 0)
    ax.set_xlabel("position", fontsize=8)
    ax.set_ylabel(f"{len(idx)} sequences", fontsize=8)
    ax.set_yticks([])
    ax.tick_params(labelsize=7)
    despine(ax, keep=("bottom",))
    legend_patches({k: c for k, c in cols.items() if c != OTHER}, ax, max_items=top)
    hl = "" if not pats else " — marked: " + "; ".join(format_pattern(p, "arrow", db.labels) for p in pats)
    ax.set_title(title or f"sequence index plot{hl}", loc="left", fontsize=10, color=INK)
    return ax


def plot_state_distribution(db, ax=None, max_steps: int = 20, top: int = 10, show_entropy: bool = True,
                            include_end: bool = False, title: str | None = None):
    """Chronogram: distribution of the events at every position, with the cross-sectional entropy."""
    toks = [[_tok(db, e) for e in s] for s in db]
    freq = Counter(t for s in toks for t in s)
    keep = [t for t, _ in freq.most_common(top)]
    cols = item_colors(keep)
    cols["other"] = OTHER
    ax = ax_or_new(ax, (8.5, 4.6))
    H = []
    for t in range(max_steps):
        c = Counter((s[t] if s[t] in keep else "other") if len(s) > t else "$" for s in toks)
        if not include_end:
            c.pop("$", None)
        n = sum(c.values())
        if n == 0:
            break
        y = 0.0
        for k in keep + ["other"] + (["$"] if include_end else []):
            v = c.get(k, 0) / n
            if v:
                ax.bar(t, v, bottom=y, width=0.92, color=cols.get(k, "#FFFFFF"), ec="none")
                y += v
        H.append(entropy(list(c.values())))
    ax.set_xlim(-0.6, len(H) - 0.4)
    ax.set_ylim(0, 1)
    ax.set_xticks(range(len(H)), [str(t + 1) for t in range(len(H))], fontsize=7)
    ax.set_xlabel("position", fontsize=8)
    ax.set_ylabel("share of the sequences still running", fontsize=8)
    despine(ax)
    if show_entropy and H:
        ax2 = ax.twinx()
        ax2.plot(range(len(H)), H, color=INK, lw=1.6, marker="o", ms=3)
        ax2.set_ylabel("entropy (bits)", fontsize=8)
        ax2.tick_params(labelsize=7)
        ax2.spines["top"].set_visible(False)
    legend_patches({k: c for k, c in cols.items()}, ax, bbox=(1.12, 1.0), max_items=top + 1)
    ax.set_title(title or "state distribution plot (chronogram)", loc="left", fontsize=10, color=INK)
    return ax


def plot_sequence_frequency(db, ax=None, top: int = 10, max_length: int | None = 15, title: str | None = None):
    """The most frequent complete sequences, bar height proportional to their frequency."""
    toks = [tuple(_tok(db, e) for e in s) for s in db]
    c = Counter(toks).most_common(top)
    cols = db_colors(db, top=14)
    ax = ax_or_new(ax, (8.5, 4.6))
    y = 0.0
    n = len(db)
    ticks = []
    for seq, cnt in c:
        h = cnt / n
        for j, t in enumerate(seq[:max_length]):
            ax.add_patch(Rectangle((j, y), 0.95, h * 0.95, fc=cols.get(t, OTHER), ec="none"))
            if h * 70 > 6:
                ax.text(j + 0.47, y + h * 0.47, shorten(t, 6), ha="center", va="center", fontsize=5.5,
                        color=text_color(cols.get(t, OTHER)))
        ticks.append((y + h / 2, f"{cnt} ({100 * h:.1f}%)"))
        y += h
    L = max((min(len(s), max_length or 10**9) for s, _ in c), default=1)
    ax.set_xlim(0, L)
    ax.set_ylim(y, 0)
    ax.set_yticks([t for t, _ in ticks], [lab for _, lab in ticks], fontsize=7)
    ax.set_xlabel("position", fontsize=8)
    despine(ax, keep=("bottom", "left"))
    ax.set_title(title or f"the {len(c)} most frequent sequences ({100 * y:.1f}% of all)", loc="left", fontsize=10, color=INK)
    return ax


def plot_dotted_chart(db, ax=None, max_sequences: int = 200, relative: bool = True, highlight=None, top: int = 14,
                      sort: str = "start", s: float = 9, title: str | None = None):
    """Dotted chart: every event a dot at (time, sequence), colored by event.

    ``relative=True`` measures time from the start of each sequence. Occurrences
    of ``highlight`` are joined by a dark line.
    """
    pat = db.pattern(highlight) if highlight is not None else None
    idx = list(range(len(db)))
    tt = [db.times[k] if db.times is not None else np.arange(len(db[k]), dtype=float) for k in idx]
    if sort == "start":
        idx.sort(key=lambda k: tt[k][0] if len(tt[k]) else 0)
    elif sort == "duration":
        idx.sort(key=lambda k: -(tt[k][-1] - tt[k][0]) if len(tt[k]) else 0)
    idx = idx[:max_sequences]
    cols = db_colors(db, top=top)
    ax = ax_or_new(ax, (9.0, 5.0))
    unit = 1.0
    if db.has_times:
        span = max((tt[k][-1] - tt[k][0]) for k in idx if len(tt[k])) if relative else 1
        unit = 3600.0 if span > 7200 else (60.0 if span > 120 else 1.0)
    for r, k in enumerate(idx):
        t = np.asarray(tt[k], dtype=float)
        t = (t - t[0]) if (relative and len(t)) else t
        t = t / unit
        xs, cs = [], []
        for j, e in enumerate(db[k]):
            xs.append(t[j])
            cs.append(cols.get(_tok(db, e), OTHER))
        ax.scatter(xs, [r] * len(xs), s=s, c=cs, lw=0)
        if pat is not None:
            o = find_occurrence(db[k], pat)
            if o is not None:
                ax.plot(t[o], [r] * len(o), color=INK, lw=1.0, alpha=0.8)
    ax.set_ylim(len(idx), -1)
    ax.set_yticks([])
    lab = {3600.0: "hours", 60.0: "minutes", 1.0: "seconds" if db.has_times else "position"}[unit]
    ax.set_xlabel(("time since the start of the sequence" if relative else "time") + f" ({lab})", fontsize=8)
    ax.set_ylabel(f"{len(idx)} sequences", fontsize=8)
    despine(ax, keep=("bottom",))
    legend_patches({k: c for k, c in cols.items() if c != OTHER}, ax, max_items=top)
    ax.set_title(title or "dotted chart", loc="left", fontsize=10, color=INK)
    return ax


def plot_sequence_logo(db, anchor=None, ax=None, before: int = 3, after: int = 5, top: int = 12, info: bool = True,
                       title: str | None = None):
    """Sequence logo of the events around an anchor (or of the first positions).

    Each column stacks the events at that relative position with heights
    :math:`p_i\\,R` where :math:`R=\\log_2 K-H` is the information content of the
    column (``info=True``; bits) or simply :math:`p_i`.
    """
    pat = db.pattern(anchor) if anchor is not None else None
    cols_by_pos: dict = {}
    for _k, s in enumerate(db):
        if pat is not None:
            o = find_occurrence(s, pat)
            if o is None:
                continue
            a = o[0]
            rel = range(-before, len(pat) + after)
            for r in rel:
                j = a + r if r < len(pat) else o[-1] + (r - len(pat) + 1)
                if 0 <= j < len(s):
                    cols_by_pos.setdefault(r, Counter())[_tok(db, s[j])] += 1
        else:
            for j, e in enumerate(s[: before + after]):
                cols_by_pos.setdefault(j, Counter())[_tok(db, e)] += 1
    K = max(len(db.alphabet), 2)
    cmap = db_colors(db, top=20)
    ax = ax_or_new(ax, (8.5, 4.2))
    positions = sorted(cols_by_pos)
    for x, r in enumerate(positions):
        c = cols_by_pos[r]
        n = sum(c.values())
        p = {t: v / n for t, v in c.items()}
        R = (np.log2(K) - entropy(list(p.values()))) if info else 1.0
        y = 0.0
        for t, v in sorted(p.items(), key=lambda kv: kv[1])[-top:]:
            h = v * R
            col = cmap.get(t, OTHER)
            ax.add_patch(Rectangle((x - 0.45, y), 0.9, h, fc=col, ec="white", lw=0.4))
            if h > 0.08 * (np.log2(K) if info else 1):
                ax.text(x, y + h / 2, shorten(t, 8), ha="center", va="center", fontsize=6.5, color=text_color(col))
            y += h
    ax.set_xlim(-0.6, len(positions) - 0.4)
    ax.set_ylim(0, np.log2(K) if info else 1.0)
    lab = []
    for r in positions:
        if pat is None:
            lab.append(str(r + 1))
        elif r < 0:
            lab.append(str(r))
        elif r < len(pat):
            lab.append(f"[{format_pattern((pat[r],), 'compact', db.labels)}]")
        else:
            lab.append(f"+{r - len(pat) + 1}")
    ax.set_xticks(range(len(positions)), lab, fontsize=7)
    ax.set_ylabel("information (bits)" if info else "probability", fontsize=8)
    despine(ax)
    what = f"around {format_pattern(pat, 'arrow', db.labels)}" if pat is not None else "of the first positions"
    ax.set_title(title or f"sequence logo {what}", loc="left", fontsize=10, color=INK)
    return ax


def plot_cover(db, summary, ax=None, max_sequences: int = 60, max_length: int | None = 40, title: str | None = None):
    """Cover of the sequences by the patterns of an MDL summary.

    Runs covered by a selected pattern are drawn as one colored block (one color
    per pattern); singletons are gray.
    """
    from ..summary import MDLSummary

    if not isinstance(summary, MDLSummary):
        raise TypeError("summary must be the result of spmviz.summary.mdl_summary")
    k = len(summary.patterns)
    cm = item_colors(list(range(k)), top=20)
    idx = sorted(range(len(db)), key=lambda i: -sum(1 for a, b, c in summary.covers[i] if c >= 0))[:max_sequences]
    ax = ax_or_new(ax, (9.0, max(3.0, 0.08 * len(idx) + 1.6)))
    L = 0
    for r, i in enumerate(idx):
        for a, b, c in summary.covers[i]:
            if max_length is not None and a >= max_length:
                break
            L = max(L, b)
            if c < 0:
                ax.add_patch(Rectangle((a + 0.1, r + 0.2), 0.8, 0.5, fc=LIGHT, ec="none"))
            else:
                ax.add_patch(Rectangle((a + 0.05, r + 0.05), b - a - 0.1, 0.8, fc=cm[c], ec="white", lw=0.5))
                if b - a >= 2:
                    ax.text((a + b) / 2, r + 0.45, str(c + 1), ha="center", va="center", fontsize=6, color="white")
    ax.set_xlim(0, min(L, max_length or L) if L else 1)
    ax.set_ylim(len(idx), 0)
    ax.set_yticks([])
    ax.set_xlabel("position", fontsize=8)
    despine(ax, keep=("bottom",))
    labs = summary.patterns.labels()
    legend_patches({f"{j + 1}: {shorten(labs[j], 30)}": cm[j] for j in range(k)}, ax, max_items=20)
    ax.set_title(title or f"MDL cover by {k} patterns (description length {100 * summary.compression:.0f}% of singletons)",
                 loc="left", fontsize=10, color=INK)
    return ax


def plot_gap_distribution(ps, top: int = 10, ax=None, which: str = "span", title: str | None = None):
    """Box plots of the time span (or the gaps) of the occurrences of the ``top`` patterns."""
    db = ps.db
    sub = ps.filter(min_length=2).top(top)
    data, names = [], []
    for k, p in enumerate(sub.patterns):
        vals = []
        for sid in sub.sids[k]:
            s = db[sid]
            t = db.times[sid] if db.times is not None else np.arange(len(s), dtype=float)
            o = find_occurrence(s, p, sub.constraints)
            if o is None:
                continue
            tt = np.asarray(t)[o]
            if which == "span":
                vals.append(tt[-1] - tt[0])
            else:
                vals.extend(np.diff(tt))
        data.append(vals)
        names.append(sub.label(k))
    ax = ax_or_new(ax, (8.0, 0.38 * len(data) + 1.6))
    bp = ax.boxplot(data, vert=False, patch_artist=True, widths=0.55, showfliers=False)
    for b in bp["boxes"]:
        b.set(facecolor="#CFE3F3", edgecolor=BRAND)
    for m in bp["medians"]:
        m.set(color=INK)
    ax.set_yticks(range(1, len(names) + 1), [shorten(n, 34) for n in names], fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel(("span" if which == "span" else "gap between consecutive events") +
                  (" (time units of the log)" if db.has_times else " (positions)"), fontsize=8)
    despine(ax)
    ax.set_title(title or f"time {which} of the occurrences of the top patterns", loc="left", fontsize=10, color=INK)
    return ax


def plot_arc_diagram(sequence, ax=None, min_length: int = 2, max_arcs: int = 80, labels: bool = True, db=None,
                     title: str | None = None):
    """Arc diagram of the repeated subsequences of one long sequence (Wattenberg, 2002).

    Consecutive non-overlapping occurrences of every maximal repeated contiguous
    subsequence of length at least ``min_length`` are joined by a semicircle
    whose thickness is the length of the repeat.
    """
    seq = [e if not isinstance(e, tuple) else (e[0] if len(e) == 1 else e) for e in sequence]
    toks = [str(db.label(t)) if db is not None and not isinstance(t, tuple) else str(t) for t in seq]
    n = len(toks)
    arcs = []
    seen = set()
    for L in range(min(n // 2, 30), min_length - 1, -1):
        pos = {}
        for i in range(n - L + 1):
            pos.setdefault(tuple(toks[i:i + L]), []).append(i)
        for sub, occ in pos.items():
            if len(occ) < 2:
                continue
            nono = [occ[0]]
            for o in occ[1:]:
                if o >= nono[-1] + L:
                    nono.append(o)
            for a, b in zip(nono, nono[1:], strict=False):
                if any(a >= x and a + L <= x + l2 and b >= y and b + L <= y + l2 for (x, y, l2) in seen):
                    continue
                seen.add((a, b, L))
                arcs.append((a, b, L, sub))
    arcs.sort(key=lambda t: -t[2])
    arcs = arcs[:max_arcs]
    cm = item_colors(list(dict.fromkeys(a[3] for a in arcs)), top=12)
    ax = ax_or_new(ax, (10.0, 4.0))
    from matplotlib.patches import Arc

    for a, b, L, sub in arcs:
        c0, c1 = a + L / 2, b + L / 2
        w = c1 - c0
        ax.add_patch(Arc(((c0 + c1) / 2, 0), w, w, theta1=0, theta2=180, lw=0.6 + 0.9 * L,
                         color=cm.get(sub, OTHER), alpha=0.45))
    cols = item_colors(list(dict.fromkeys(toks)), top=14)
    for i, t in enumerate(toks):
        ax.add_patch(Rectangle((i, -0.6), 0.95, 0.5, fc=cols.get(t, OTHER), ec="none"))
        if labels and n <= 80:
            ax.text(i + 0.47, -0.85, shorten(t, 5), ha="center", va="top", fontsize=5.5, rotation=90, color=INK)
    hmax = max((b - a) / 2 for a, b, *_ in arcs) if arcs else 1
    ax.set_xlim(-0.5, n + 0.5)
    ax.set_ylim(-2.5 if labels and n <= 80 else -1, hmax + 0.5)
    clean(ax, equal=False)
    ax.set_title(title or f"arc diagram: {len(arcs)} repeats of length ≥ {min_length}", loc="left", fontsize=10, color=INK)
    return ax


def plot_episode_timeline(episodes, top: int = 8, ax=None, min_length: int = 2, title: str | None = None):
    """Minimal occurrences of the most frequent serial episodes on the time axis.

    One row per episode; each minimal occurrence is a horizontal segment from its
    first to its last event (Jentner et al., 2017, feature alignment).
    """
    ep = episodes.filter(min_length=min_length)
    order = np.argsort(-ep.frequency)[:top]
    ax = ax_or_new(ax, (10.0, 0.42 * len(order) + 1.6))
    cm = item_colors(list(range(len(order))))
    names = ep.labels()
    for r, k in enumerate(order):
        occ = ep.occurrences[k]
        for ts, te in occ:
            ax.plot([ts, te], [r, r], color=cm[r], lw=4, solid_capstyle="butt", alpha=0.85)
            ax.plot([ts, te], [r, r], "|", color=INK, ms=6, mew=0.6)
    ax.set_yticks(range(len(order)), [f"{shorten(names[k], 30)}  ({ep.frequency[k]:.2f})" for k in order], fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel("time", fontsize=8)
    ax.grid(True, axis="x", color="0.93", lw=0.5)
    despine(ax, keep=("bottom",))
    ax.set_title(title or f"minimal occurrences of the top serial episodes (window {ep.window:g})", loc="left",
                 fontsize=10, color=INK)
    return ax

