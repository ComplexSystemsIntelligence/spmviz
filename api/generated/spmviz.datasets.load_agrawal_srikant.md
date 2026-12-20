> The customer-sequence example of Agrawal & Srikant (1995), Mining sequential patterns. Five customers with items 10–90; at 25% minimum support (two customers) the maximal sequential patterns are <(30)(90)> and <(30)(40 70)>.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.datasets.load_agrawal_srikant.html

# spmviz.datasets.load_agrawal_srikant

spmviz.datasets.load_agrawal_srikant()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/datasets/_bundled.html#load_agrawal_srikant)

The customer-sequence example of Agrawal & Srikant (1995), *Mining sequential patterns*.

Five customers with items 10–90; at 25% minimum support (two customers) the maximal sequential patterns are `<(30)(90)>` and `<(30)(4070)>`.

Examples

```
>>> db = load_agrawal_srikant()
>>> import spmviz as sv
>>> sv.mine(db, 2, maximal=True).labels("angle")
['⟨30 90⟩', '⟨30 (40 70)⟩']

```
