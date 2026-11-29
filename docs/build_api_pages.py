"""Generate docs/api/*.rst (autosummary stubs) from the public API of every module."""

from __future__ import annotations

import importlib
import inspect
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent / "api"
ROOT.mkdir(exist_ok=True)

SECTIONS = [
    ("spmviz.data", "Sequence databases and patterns",
     "SequenceDatabase, pattern parsing and formatting, containment under gap, span and time constraints."),
    ("spmviz.patterns", "Pattern sets", "The PatternSet container: supports, supporting sequences, parents, confidences, tables."),
    ("spmviz.mining", "Mining algorithms",
     "PrefixSpan, CM-SPAM, SPAM, SPADE, GSP, top-k, closed/maximal/generator patterns, episodes, sequential rules."),
    ("spmviz.backends", "External back ends", "Adapters to the prefixspan, seq2pat and gsppy packages and to SPMF."),
    ("spmviz.measures", "Measures", "Interestingness measures, continuation distributions, contrasts, pattern similarities."),
    ("spmviz.networks", "Graphs", "Extension network, confidence closure, prefix trees, transition graphs, lattices, "
     "higher-order networks, communities."),
    ("spmviz.embedding", "Embeddings", "Classical MDS, SMACOF, similarity network fusion, landscapes."),
    ("spmviz.layout", "Layouts", "Radial and layered tree layouts, Sugiyama-style layered layout."),
    ("spmviz.nbvfs", "NBVFS maps", "The WN, CM, TM and fused maps of Bántay and Abonyi (2024)."),
    ("spmviz.summary", "MDL summaries", "A few patterns that compress the database."),
    ("spmviz.predict", "Prediction", "Next-event prediction from the longest matching frequent sequence."),
    ("spmviz.viz", "Static visualizations", "More than thirty matplotlib views of sequences and patterns."),
    ("spmviz.interactive", "Interactive figures", "Plotly sunbursts, icicles, treemaps, Sankey diagrams and maps; pyvis networks."),
    ("spmviz.io", "Import and export", "SPMF, CSV, JSON, XES, GEXF, GraphML, GML, Cytoscape, DOT, Pajek, Excel, igraph."),
    ("spmviz.datasets", "Data sets", "Bundled examples, generators and the SPMF benchmark fetcher."),
]


def kind(obj):
    if inspect.isclass(obj):
        return "class"
    if callable(obj):
        return "function"
    return "data"


def main():
    index = ["API reference", "=" * 13, "",
             "The public API of ``spmviz`` by module. Functions that take a network take its adjacency "
             "matrix ``adj`` (rows are start nodes); functions that take a system take the state matrix "
             "``A`` (its transpose). The notation is the one of the :doc:`book <../book>`.", "",
             ".. toctree::", "   :maxdepth: 1", ""]
    for modname, title, blurb in SECTIONS:
        mod = importlib.import_module(modname)
        names = list(getattr(mod, "__all__", []))
        classes = [n for n in names if kind(getattr(mod, n)) == "class"]
        funcs = [n for n in names if kind(getattr(mod, n)) == "function"]
        data = [n for n in names if kind(getattr(mod, n)) == "data"]
        slug = modname.split(".")[-1]
        lines = [f"{title}", "=" * len(title), "", f".. currentmodule:: {modname}", "",
                 f".. automodule:: {modname}", "   :no-members:", "", blurb, ""]
        for heading, items, tmpl in [("Classes", classes, "autosummary/class.rst"),
                                     ("Functions", funcs, "autosummary/function.rst"), ("Constants", data, None)]:
            if not items:
                continue
            lines += [heading, "-" * len(heading), "", ".. autosummary::", "   :toctree: generated/"]
            if tmpl:
                lines.append(f"   :template: {tmpl}")
            lines.append("")
            lines += [f"   {n}" for n in items]
            lines.append("")
        (ROOT / f"{slug}.rst").write_text("\n".join(lines))
        index.append(f"   {slug}")
    (ROOT / "index.rst").write_text("\n".join(index) + "\n")
    print("api pages written")


if __name__ == "__main__":
    main()
