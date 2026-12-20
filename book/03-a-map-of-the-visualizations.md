# 3 A map of the visualizations of frequent sequences

> Visualizations of event sequences and of frequent sequences have been proposed in at least four communities: data mining, visual analytics, process mining, and social-science sequence analysis.

Source: https://complexsystemsintelligence.github.io/spmviz/book/03-a-map-of-the-visualizations.html

## Chapter 3
A map of the visualizations of frequent sequences

Visualizations of event sequences and of frequent sequences have been proposed in at least four communities: data mining, visual analytics, process mining, and social-science sequence analysis. This chapter surveys them and arranges them by the object they draw — individual sequences, transitions, prefix structures, pattern sets, or the relation between patterns and sequences — and by the question they answer. The arrangement is the plan of the following chapters, and its last table lists, for every technique, its origin and its implementation in spmviz.

### 3.1 Problem and idea

The visual analysis of event sequences has been surveyed several times. Guo and co-authors organize more than a hundred systems by the analysis task (summarization, prediction, anomaly detection, comparison) and by the visual representation [[14]]; Yeshchenko and Mendling survey event-sequence analysis and visualization across process mining and visual analytics [[15]]; Jentner and Keim review the visualization of patterns, sequential ones included [[16]]. The surveys agree on a basic distinction. Some views draw the sequences — one row per case, or an aggregation of all cases into a tree or a flow — and let the eye find the patterns. Others draw the patterns that an algorithm has found, as a list, a network, a lattice or a map. A third group connects the two by laying patterns back onto the sequences that support them. For an analyst who has mined frequent sequences, a more useful organization starts from the relation the view makes visible, because the relation determines the questions that the view can answer.

### 3.2 Five objects, five families

Figure [3.1] arranges the techniques by the object they draw, from the individual sequence to the pattern set.

![Figure 3.1](https://complexsystemsintelligence.github.io/spmviz/book/main_web3x.svg)

Figure 3.1. Five families of visualizations, arranged by the object they draw. From the left, the views aggregate the cases more and more; from the right, they abstract the data by mining. Pattern-centred views (red and purple) are the subject of most of the new methods of the book.

Sequences. The sequence index plot of social-science sequence analysis draws every case as a row of colored cells [[18], [19]]. It hides nothing, which is its strength for a few hundred cases and its weakness for more; sorting the rows (by a pattern, by length, by a clustering) decides what can be seen. The state distribution plot or chronogram stacks the states seen at each position, the sequence frequency plot the most frequent complete sequences [[18]], and the relative frequency sequence plot of Fasang and Liao draws representative sequences of equal-sized groups [[39]]. Process mining contributed the dotted chart, which places every event at its time and case [[40]], bioinformatics the sequence logo, which stacks the symbols of aligned positions with heights proportional to their information content [[41]], and text visualization the arc diagram, which joins repeated subsequences of one long string [[42]].

Transitions. The simplest aggregation keeps consecutive pairs only. The directly-follows graph of process mining [[17]] and the first-order Markov chain are the same object; drawn as a matrix it becomes the transition matrix, drawn step by step it becomes MatrixWave, a chain of transition matrices between consecutive positions [[43]], and drawn on a circle it becomes a chord diagram [[44]]. Sankey or alluvial diagrams follow the cases from step to step [[45]]; Frequence used them to show frequent event sequences of patients [[46]], and DecisionFlow extended them to thousands of event types [[47]]. Sequence braiding draws the flows of sequences together with their attributes [[48]]. All first-order views forget where a case came from. Higher-order networks keep this memory where it matters: Rosvall and co-authors showed that second-order Markov dynamics change the communities found in flow networks [[49]], and Xu, Wickramarathne and Chawla introduced variable-order networks in which a node may carry its recent history [[50]].

Prefix structures. Merging the common prefixes of the sequences gives a tree, the oldest aggregation of event sequences. The sunburst draws it as rings [[51]], the icicle as stacked bars [[52]]; Session Viewer applied such views to web sessions [[53]], LifeFlow placed every node at the mean time since the start [[54]], EventFlow simplified the tree by merging rare branches [[55]], and CoreFlow extracted the branching patterns from it [[56]]. The word tree of Wattenberg and Viégas grows the tree from a chosen word [[57]]; the double tree grows it in both directions [[58]], and Krause and co-authors enriched double trees of event sequences with category-based comparison [[59]]. ActiviTree explores activity sequences by graph similarity [[60]].

Pattern sets. Systems that mine first and draw afterwards usually show the patterns as a list of glyphs, linked to other views: Frequence [[46]], the clinical event-pattern methodology of Gotz, Wang and Perer [[61]], the clickstream explorer of Liu and co-authors [[62]], and the pattern-growth explorer of Vrotsou and Nordman, which lets the analyst steer the mining itself [[63]]. Stolper, Perer and Gotz plotted the patterns as points in the plane of two measures while the mining was still running [[64]]. Association-rule visualization contributed the grouped matrix of Hahsler and Karpienko [[65], [66]], and set visualization the UpSet plot [[67]]. Summaries by the minimum description length principle select a few patterns that compress the data [[68], [69], [70]], and Sequence Synopsis draws such a summary as a set of representative paths [[71]]. The network-based views of Bántay and Abonyi draw the pattern set itself as a weighted network of extensions and as two maps [[1]].

Patterns and sequences. The relation between a pattern set and the cases is a binary matrix, the pattern–sequence incidence matrix. Seriated, it shows blocks of patterns supported by the same cases [[72]]; summarized as a similarity it becomes the transaction map of NBVFS; and laid onto an index plot or a dotted chart it shows where a pattern occurs. For dense relations, matrix views are more readable than node-link diagrams [[73]].

### 3.3 Which view answers which question

The questions of an analysis are more stable than the views. Table [3.1] arranges the views of the book by the questions they answer best; most questions have more than one good answer, and the examples of the following chapters show the same data in several views.

Table 3.1. Questions about event sequences and the views that answer them.

| Question | Views (chapter) |
|---|---|
| How do the cases begin, and how do they branch? | sunburst, icicle, prefix tree, Sankey ([5](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#trees-of-prefixes-and-patterns), [6](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#flows-and-transitions)) |
| Where is the next step unpredictable? | continuation-entropy tree, prediction view ([5](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#trees-of-prefixes-and-patterns),[10](https://complexsystemsintelligence.github.io/spmviz/book/10-benchmarks-and-case-studies.html#benchmarks-and-case-studies)) |
| What happens before and after an event? | word tree, double tree, sequence logo, anchored Sankey ([5](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#trees-of-prefixes-and-patterns), [8](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#sequence-views-and-summaries), [6](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#flows-and-transitions)) |
| How long do the steps take? | LifeFlow icicle, dotted chart, span box plots ([5](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#trees-of-prefixes-and-patterns),[8](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#sequence-views-and-summaries)) |
| Which event follows which? | directly-follows graph, transition matrix, MatrixWave, chord ([6](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#flows-and-transitions)) |
| Does the next step depend on the history? | higher-order network ([6](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#flows-and-transitions)) |
| Which frequent sequences grow out of which? | extension network NBVFS-WN, growth Sankey, lattice ([4](https://complexsystemsintelligence.github.io/spmviz/book/04-network-based-visualization-of-frequent.html#networkbased-visualization-of-frequent-sequences), [6](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#flows-and-transitions), [7](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#matrices-maps-and-sets)) |
| Which patterns belong to the same scenario or sub-process? | NBVFS-CM and -TM maps, fused map, communities, incidence and similarity matrices, landscape ([4](https://complexsystemsintelligence.github.io/spmviz/book/04-network-based-visualization-of-frequent.html#networkbased-visualization-of-frequent-sequences), [7](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#matrices-maps-and-sets)) |
| Which patterns are interesting rather than merely frequent? | measure scatter, grouped rule matrix ([7](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#matrices-maps-and-sets)) |
| How do two groups of cases differ? | contrast sunburst, contrast table, per-group chords ([5](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#trees-of-prefixes-and-patterns), [6](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#flows-and-transitions)) |
| Where in the cases does a pattern occur? | index plot and dotted chart with highlighted patterns, MDL cover ([8](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#sequence-views-and-summaries)) |
| What is the shortest faithful summary? | closed and maximal sets, MDL summary, glyph table ([2](https://complexsystemsintelligence.github.io/spmviz/book/02-sequences-patterns-and-their-mining.html#sequences-patterns-and-their-mining), [8](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#sequence-views-and-summaries)) |

### 3.4 The catalogue

Table [3.2] lists the techniques implemented in spmviz with their origin. Views marked new were developed for this book; their construction is explained in the chapter given in the last column.



Table 3.2: Visualizations of frequent sequences and their implementation in spmviz.
|  |
|---|
| Technique | Origin | spmviz function | Ch. |
|  |
|  |  |  |  |
| glyph table of patterns | [[46],[62]] | plot_patterns | [2](https://complexsystemsintelligence.github.io/spmviz/book/02-sequences-patterns-and-their-mining.html#sequences-patterns-and-their-mining) |
| pattern explosion curve | [[31]] | plot_explosion | [2](https://complexsystemsintelligence.github.io/spmviz/book/02-sequences-patterns-and-their-mining.html#sequences-patterns-and-their-mining) |
| weighted extension network (WN) | [[1]] | NBVFS("wn"), plot_nbvfs_wn | [4](https://complexsystemsintelligence.github.io/spmviz/book/04-network-based-visualization-of-frequent.html#networkbased-visualization-of-frequent-sequences) |
| confidence-based MDS map (CM) | [[1]] | NBVFS("cm"), plot_nbvfs_cm | [4](https://complexsystemsintelligence.github.io/spmviz/book/04-network-based-visualization-of-frequent.html#networkbased-visualization-of-frequent-sequences) |
| transaction-based MDS map (TM) | [[1]] | NBVFS("tm"), plot_nbvfs_tm | [4](https://complexsystemsintelligence.github.io/spmviz/book/04-network-based-visualization-of-frequent.html#networkbased-visualization-of-frequent-sequences) |
| fused similarity map | new, after [[74]] | NBVFS("fused") | [4](https://complexsystemsintelligence.github.io/spmviz/book/04-network-based-visualization-of-frequent.html#networkbased-visualization-of-frequent-sequences) |
| pattern communities and sub-logs | new, after [[75]] | pattern_communities, sublogs, plot_communities | [4](https://complexsystemsintelligence.github.io/spmviz/book/04-network-based-visualization-of-frequent.html#networkbased-visualization-of-frequent-sequences) |
| prefix (pattern) tree | [[53],[56]] | plot_prefix_tree | [5](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#trees-of-prefixes-and-patterns) |
| sunburst | [[51]] | plot_sunburst | [5](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#trees-of-prefixes-and-patterns) |
| icicle, LifeFlow | [[52],[54]] | plot_icicle | [5](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#trees-of-prefixes-and-patterns) |
| word tree, double tree | [[57],[58],[59]] | plot_double_tree | [5](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#trees-of-prefixes-and-patterns) |
| continuation-entropy tree | new | plot_prefix_tree(color_by="entropy") | [5](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#trees-of-prefixes-and-patterns) |
| contrast sunburst and table | new, after [[76]] | plot_sunburst(color_by="contrast"), measures.contrast | [5](https://complexsystemsintelligence.github.io/spmviz/book/05-trees-of-prefixes-and-patterns.html#trees-of-prefixes-and-patterns) |
| Sankey (alluvial) diagram | [[45],[46]] | plot_sankey | [6](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#flows-and-transitions) |
| directly-follows graph | [[17]] | plot_transition_graph | [6](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#flows-and-transitions) |
| transition matrix, MatrixWave | [[43]] | plot_transition_matrix, plot_matrixwave | [6](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#flows-and-transitions) |
| chord diagram | [[44]] | plot_chord | [6](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#flows-and-transitions) |
| growth Sankey of the extension tree | new | plot_growth_sankey | [6](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#flows-and-transitions) |
| pattern-induced higher-order network | new, after [[50]] | higher_order_network, plot_hon | [6](https://complexsystemsintelligence.github.io/spmviz/book/06-flows-and-transitions.html#flows-and-transitions) |
| pattern–sequence incidence matrix | [[72]] | plot_incidence | [7](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#matrices-maps-and-sets) |
| seriated similarity matrix | [[72],[73]] | plot_similarity_matrix, seriate | [7](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#matrices-maps-and-sets) |
| grouped matrix of sequential rules | [[65]] | plot_rules_matrix | [7](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#matrices-maps-and-sets) |
| measure scatter plot | [[64]] | plot_pattern_scatter | [7](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#matrices-maps-and-sets) |
| pattern landscape | new | plot_landscape | [7](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#matrices-maps-and-sets) |
| lattice (Hasse diagram) | [[31]] | plot_lattice | [7](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#matrices-maps-and-sets) |
| UpSet plot | [[67]] | plot_upset | [7](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#matrices-maps-and-sets) |
| sequence index plot | [[18],[19]] | plot_sequence_index | [8](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#sequence-views-and-summaries) |
| state distribution plot (chronogram) | [[18]] | plot_state_distribution | [8](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#sequence-views-and-summaries) |
| sequence frequency plot | [[18]] | plot_sequence_frequency | [8](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#sequence-views-and-summaries) |
| dotted chart | [[40]] | plot_dotted_chart | [8](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#sequence-views-and-summaries) |
| gap and span distributions | new | plot_gap_distribution | [8](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#sequence-views-and-summaries) |
| sequence logo | [[41]] | plot_sequence_logo | [8](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#sequence-views-and-summaries) |
| arc diagram | [[42]] | plot_arc_diagram | [8](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#sequence-views-and-summaries) |
| episode timeline | [[38]] | plot_episode_timeline | [8](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#sequence-views-and-summaries) |
| MDL cover plot | [[69],[71]] | plot_cover | [8](https://complexsystemsintelligence.github.io/spmviz/book/08-sequence-views-and-summaries.html#sequence-views-and-summaries) |
| next-event prediction view | [[3],[37]] | plot_prediction | [10](https://complexsystemsintelligence.github.io/spmviz/book/10-benchmarks-and-case-studies.html#benchmarks-and-case-studies) |
| overview dashboard | new | plot_overview | [10](https://complexsystemsintelligence.github.io/spmviz/book/10-benchmarks-and-case-studies.html#benchmarks-and-case-studies) |

### 3.5 Further reading

Guo and co-authors [[14]] give the most systematic review of the visual analysis of event sequences, with a taxonomy of tasks; Yeshchenko and Mendling [[15]] connect it to process mining. Behrisch and co-authors [[72]] review the seriation of matrices, which underlies several views of chapter [7](https://complexsystemsintelligence.github.io/spmviz/book/07-matrices-maps-and-sets.html#matrices-maps-and-sets), and Borg and Groenen [[20]] the multidimensional scaling behind the maps of chapter [4](https://complexsystemsintelligence.github.io/spmviz/book/04-network-based-visualization-of-frequent.html#networkbased-visualization-of-frequent-sequences).
