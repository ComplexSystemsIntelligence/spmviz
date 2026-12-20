> Similarity network fusion of several similarity matrices (values in [0, 1]). Each network is diffused through the others with its own k-nearest-neighbour kernel;

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.embedding.snf.html

# spmviz.embedding.snf

spmviz.embedding.snf(*similarities*, *knn=10*, *iterations=20*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/embedding.html#snf)

Similarity network fusion of several similarity matrices (values in [0, 1]).

Each network is diffused through the others with its own k-nearest-neighbour kernel; the fused similarity is rescaled to [0, 1] with ones on the diagonal.
