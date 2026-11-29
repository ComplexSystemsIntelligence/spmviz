"""spmviz: mining and visualization of frequent sequential patterns.

The package mines frequent sequences with built-in algorithms (PrefixSpan,
CM-SPAM, SPAM, SPADE, GSP, top-k, episodes) or external back ends, and offers
more than thirty visualizations of the results: the network-based methods of
Bántay & Abonyi (2024) — the weighted extension network and the confidence- and
transaction-based MDS maps — together with prefix trees, sunbursts, icicles,
double trees, Sankey and transition diagrams, matrix views, pattern lattices,
sequence index plots, sequence logos, MDL summaries and new methods such as
continuation-entropy trees, pattern-induced higher-order networks, pattern
communities and pattern landscapes. Every result exports to networkx, pandas,
GraphML, GEXF, Cytoscape, JSON and SPMF.
"""

from . import backends, datasets, embedding, io, layout, measures, networks, predict, summary
from .data import (
    Constraints,
    SequenceDatabase,
    as_pattern,
    contains,
    find_occurrence,
    format_pattern,
    is_subpattern,
    parent_pattern,
    pattern_length,
)
from .mining import (
    EpisodeSet,
    cmspam,
    gsp,
    mine,
    mine_episodes,
    prefixspan,
    sequential_rules,
    spade,
    spam,
    topk,
)
from .nbvfs import NBVFS
from .patterns import PatternSet
from .predict import predict_next
from .summary import mdl_summary

__version__ = "1.0.1"

__all__ = [
    "NBVFS",
    "Constraints",
    "EpisodeSet",
    "PatternSet",
    "SequenceDatabase",
    "__version__",
    "as_pattern",
    "backends",
    "cmspam",
    "contains",
    "datasets",
    "embedding",
    "find_occurrence",
    "format_pattern",
    "gsp",
    "io",
    "is_subpattern",
    "layout",
    "mdl_summary",
    "measures",
    "mine",
    "mine_episodes",
    "networks",
    "parent_pattern",
    "pattern_length",
    "predict",
    "predict_next",
    "prefixspan",
    "sequential_rules",
    "spade",
    "spam",
    "summary",
    "topk",
]
