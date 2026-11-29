# spmviz — design contract

This document is the single source of truth for notation, API conventions and
code organisation. Every module, docstring, example and book chapter follows it.
The visual identity and the book conventions are shared with the sister projects
`fuzzyclust`, `graphclust` and `nocad` (ComplexSystemsIntelligence).

## 1. Unified notation (docstrings, Sphinx and the book)

| Symbol | Meaning | Code name |
|---|---|---|
| $\mathcal{I}$ | alphabet of items (events, actions, alarms, pages, words) | `db.alphabet` |
| $\mathcal{D}=\{s_1,\dots,s_n\}$ | sequence database | `SequenceDatabase` |
| $n$ | number of sequences | `n_sequences` |
| $s=\langle X_1,\dots,X_\ell\rangle$ | sequence of itemsets (elements), $X_j\subseteq\mathcal{I}$, $X_j\neq\emptyset$ | `db[i]` |
| $t_1\le\dots\le t_\ell$ | optional timestamps of the elements | `db.times[i]` |
| $\varphi=\langle Y_1,\dots,Y_m\rangle$ | sequential pattern | `Pattern` (tuple of tuples) |
| $\lvert\varphi\rvert$ | length of a pattern: number of items | `length` |
| $m$ | size of a pattern: number of itemsets | `size` |
| $\varphi\sqsubseteq s$ | containment: indices $j_1<\dots<j_m$ with $Y_k\subseteq X_{j_k}$ | `contains` |
| $g_{\min}\le j_{k+1}-j_k\le g_{\max}$ | gap constraints (index units, SPMF convention: $g_{\max}=1$ means adjacent elements) | `min_gap`, `max_gap` |
| $j_m-j_1\le w$ | span (window) constraint | `max_span` |
| $\operatorname{sid}(\varphi)$ | supporting sequences (indices into $\mathcal{D}$) | `ps.sids[i]` |
| $\sigma(\varphi)=\lvert\operatorname{sid}(\varphi)\rvert$ | (absolute) support | `support` |
| $\sigma(\varphi)/n$ | relative support | `rel_support` |
| $\sigma_{\min}$ | minimum support; a float in $(0,1]$ is relative, an int $\ge 1$ absolute; relative thresholds are rounded up as in SPMF | `min_support` |
| $\pi(\varphi)$ | parent: $\varphi$ with its last item removed | `ps.parent(i)` |
| $c(\varphi)=\sigma(\varphi)/\sigma(\pi(\varphi))$ | (extension) confidence; $c=1$ for single items | `confidence` |
| $\bar c(\varphi)=\sigma(\varphi)/\sigma(\langle y_1\rangle)$ | cumulative confidence (product of the confidences along the prefix chain) | `cum_confidence` |
| $N$ | number of patterns | `n_patterns` |
| $\mathbf{A}\in[0,1]^{N\times N}$ | confidence adjacency, $a_{ij}=c(\varphi_j)$ if $\pi(\varphi_j)=\varphi_i$ | `confidence_matrix` |
| $\mathbf{A}^{*}$ | max-product transitive closure of $\max(\mathbf{A},\mathbf{A}^{\mathsf T})$ | `transitive_confidence` |
| $\mathbf{T}\in\{0,1\}^{N\times n}$ | pattern–sequence incidence matrix | `ps.incidence()` |
| $\mathbf{J}$ | Jaccard similarity of supporting sequence sets | `transaction_similarity` |
| $\mathbf{D}=\mathbf{1}-\mathbf{S}$ | dissimilarity from a similarity | — |
| $\mathbf{Y}\in\mathbb{R}^{N\times 2}$ | 2-D embedding (MDS) | `positions_` |
| $P(e\mid\varphi)$ | continuation distribution after an occurrence of $\varphi$ ($e=\$$ marks the end) | `continuation` |
| $H(\varphi)$ | continuation entropy in bits | `entropy` |

Conventions:
* Sequences and patterns are 0-indexed in code; the book writes $s_1,\dots,s_n$.
* Items are any hashable, orderable Python objects (int, str). Inside the miners
  they are encoded as consecutive integers; the canonical order of items inside an
  itemset is the order of these codes (natural order of the original items).
* Patterns are tuples of tuples: `(("a",), ("b", "c"))` is $\langle a\,(bc)\rangle$.
  Every public function also accepts a string (`"a b c"`, `"a (b c)"`) or a list.
* The parent of a pattern removes the *last item*; with gap constraints the set of
  frequent patterns is prefix-closed, so the extension network is a forest rooted
  at the frequent single items.

## 2. API contract

### Inputs
* `SequenceDatabase` holds the data; constructors: list of lists, strings,
  `from_event_log` (pandas long table: case, activity, timestamp), `from_spmf`,
  `from_pm4py`, `from_wide` (state sequences in columns).
* `mine(db, min_support, algorithm=..., **constraints)` returns a `PatternSet`.
* Every analysis or plotting function takes a `PatternSet` (or a database where
  the raw sequences are drawn) and never mutates its inputs.

### Results
* `PatternSet` is an immutable container: patterns, supports, supporting
  sequence ids, the parameters of the run and a reference to the database.
  `ps.to_frame()` is a pandas table with one row per pattern and all measures.
* Graph builders return `networkx.DiGraph`/`Graph` objects whose node and edge
  attributes are plain Python scalars (strings, floats, ints), so that every
  graph can be written to GraphML, GEXF, GML, JSON or Cytoscape without loss.
  Layout coordinates are stored as node attributes `x`, `y`.
* Estimators follow the scikit-learn conventions: `NBVFS(method=...).fit(ps)`,
  fitted attributes with a trailing underscore, `get_params`/`set_params`.

### Plotting
* Every `plot_*` function returns the matplotlib `Axes` (or `Figure` for
  multi-panel figures), accepts `ax=`, and uses the shared palette: the
  Okabe–Ito colors for items (stable across figures of one database), Pannon
  blue `#285780` for structure, gray for context.
* Interactive figures (`spmviz.interactive`) return plotly figures or write
  self-contained HTML; plotly and pyvis are optional dependencies.

### Algorithms (built in, pure Python)
* `prefixspan` — pattern growth with pseudo-projection, any constraint;
* `cmspam`, `spam` — vertical bitmaps (Python big integers) with and without
  co-occurrence pruning, gap constraints;
* `spade` — vertical id-lists, equivalence classes;
* `gsp` — level-wise candidate generation, any constraint;
* `topk` — top-k by support (TKS-style raising of the threshold);
* closed, maximal and generator patterns by post-processing; serial and
  parallel episodes (WINEPI, MINEPI); sequential rules; contrast patterns.
* External back ends are optional adapters returning the same `PatternSet`:
  `prefixspan` (PyPI), `seq2pat`, `gsppy` and SPMF (`spmf.jar`).

## 3. Code organisation

| Module | Contents |
|---|---|
| `spmviz.data` | `SequenceDatabase`, pattern parsing/formatting, containment |
| `spmviz.patterns` | `PatternSet` |
| `spmviz.mining` | built-in miners, post-processing, episodes, rules |
| `spmviz.backends` | adapters to external packages |
| `spmviz.measures` | pattern measures, continuation, contrast, similarities |
| `spmviz.networks` | extension network, matrices, closure, prefix tree, transition graph, lattice, higher-order network, communities |
| `spmviz.embedding` | classical MDS, SMACOF, similarity network fusion, landscapes |
| `spmviz.layout` | radial and layered tree layouts |
| `spmviz.nbvfs` | `NBVFS` estimator (WN, CM, TM of Bántay & Abonyi, 2024) |
| `spmviz.summary` | MDL pattern-set summarisation |
| `spmviz.predict` | prefix matching and continuation prediction |
| `spmviz.viz` | static visualizations (matplotlib) |
| `spmviz.interactive` | plotly and pyvis figures |
| `spmviz.io` | import and export of databases, pattern sets and graphs |
| `spmviz.datasets` | bundled data, generators, benchmark fetchers |
