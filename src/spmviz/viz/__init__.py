"""Static visualizations of sequences and frequent sequential patterns (matplotlib).

Every function returns the matplotlib ``Axes`` it drew on (multi-panel views
return the ``Figure``) and accepts an ``ax`` argument; none calls ``plt.show()``.

=========================  =====================================================================
family                     functions
=========================  =====================================================================
NBVFS (Bántay & Abonyi)    :func:`plot_nbvfs`, :func:`plot_nbvfs_wn`, :func:`plot_nbvfs_cm`, :func:`plot_nbvfs_tm`
pattern lists              :func:`plot_patterns`, :func:`plot_prediction`
trees                      :func:`plot_prefix_tree`, :func:`plot_sunburst`, :func:`plot_icicle`, :func:`plot_double_tree`
flows                      :func:`plot_sankey`, :func:`plot_growth_sankey`, :func:`plot_transition_graph`,
                           :func:`plot_chord`, :func:`plot_matrixwave`, :func:`plot_hon`
matrices                   :func:`plot_transition_matrix`, :func:`plot_incidence`, :func:`plot_similarity_matrix`,
                           :func:`plot_rules_matrix`
placements                 :func:`plot_pattern_scatter`, :func:`plot_embedding`, :func:`plot_communities`,
                           :func:`plot_landscape`
sets                       :func:`plot_lattice`, :func:`plot_upset`, :func:`plot_explosion`
sequences                  :func:`plot_sequence_index`, :func:`plot_state_distribution`, :func:`plot_sequence_frequency`,
                           :func:`plot_dotted_chart`, :func:`plot_sequence_logo`, :func:`plot_cover`,
                           :func:`plot_gap_distribution`, :func:`plot_arc_diagram`, :func:`plot_episode_timeline`
overview                   :func:`plot_overview`
=========================  =====================================================================
"""

from ._style import BRAND, CATEGORICAL, OKABE_ITO, db_colors, item_colors
from .dashboard import plot_overview
from .flows import plot_chord, plot_growth_sankey, plot_hon, plot_matrixwave, plot_sankey, plot_transition_graph
from .matrices import plot_incidence, plot_rules_matrix, plot_similarity_matrix, plot_transition_matrix, seriate
from .nbvfs import plot_nbvfs, plot_nbvfs_cm, plot_nbvfs_tm, plot_nbvfs_wn
from .patterns import plot_patterns, plot_prediction
from .projections import embed_patterns, plot_communities, plot_embedding, plot_landscape, plot_pattern_scatter
from .sequences import (
    plot_arc_diagram,
    plot_cover,
    plot_dotted_chart,
    plot_episode_timeline,
    plot_gap_distribution,
    plot_sequence_frequency,
    plot_sequence_index,
    plot_sequence_logo,
    plot_state_distribution,
)
from .sets import plot_explosion, plot_lattice, plot_upset
from .trees import plot_double_tree, plot_icicle, plot_prefix_tree, plot_sunburst, tree_data

__all__ = [
    "BRAND",
    "CATEGORICAL",
    "OKABE_ITO",
    "db_colors",
    "embed_patterns",
    "item_colors",
    "plot_arc_diagram",
    "plot_chord",
    "plot_communities",
    "plot_cover",
    "plot_dotted_chart",
    "plot_double_tree",
    "plot_embedding",
    "plot_episode_timeline",
    "plot_explosion",
    "plot_gap_distribution",
    "plot_growth_sankey",
    "plot_hon",
    "plot_icicle",
    "plot_incidence",
    "plot_landscape",
    "plot_lattice",
    "plot_matrixwave",
    "plot_nbvfs",
    "plot_nbvfs_cm",
    "plot_nbvfs_tm",
    "plot_nbvfs_wn",
    "plot_overview",
    "plot_pattern_scatter",
    "plot_patterns",
    "plot_prediction",
    "plot_prefix_tree",
    "plot_rules_matrix",
    "plot_sankey",
    "plot_sequence_frequency",
    "plot_sequence_index",
    "plot_sequence_logo",
    "plot_similarity_matrix",
    "plot_state_distribution",
    "plot_sunburst",
    "plot_transition_graph",
    "plot_transition_matrix",
    "plot_upset",
    "seriate",
    "tree_data",
]
