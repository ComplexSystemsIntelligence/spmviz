> Embed a dissimilarity matrix; returns (Y, stress). method="smacof" (metric MDS, default), "classical", "sklearn" (sklearn.manifold.MDS, random restarts) or "umap" / "tsne" for neighbourhood embeddings of large pattern sets…

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.embedding.mds.html

# spmviz.embedding.mds

spmviz.embedding.mds(*D*, *method='smacof'*, *n_components=2*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/embedding.html#mds)

Embed a dissimilarity matrix; returns `(Y,stress)`.

`method="smacof"` (metric MDS, default), `"classical"`, `"sklearn"` (`sklearn.manifold.MDS`, random restarts) or `"umap"`/`"tsne"` for neighbourhood embeddings of large pattern sets (optional packages).
