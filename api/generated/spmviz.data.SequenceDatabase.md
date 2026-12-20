> A database of sequences of itemsets with optional timestamps and attributes. Each sequence is an iterable of elements; an element is an item or an iterable of items (an itemset). A string is split into its characters.

Source: https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.data.SequenceDatabase.html

# spmviz.data.SequenceDatabase

classspmviz.data.SequenceDatabase(*sequences*, *times=None*, *ids=None*, *attributes=None*, *labels=None*, *name=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A database of sequences of itemsets with optional timestamps and attributes.

Parameters:

**sequences**[iterable](https://docs.python.org/3/glossary.html#term-iterable)

Each sequence is an iterable of elements; an element is an item or an iterable of items (an itemset). A string is split into its characters.

**times**[iterable](https://docs.python.org/3/glossary.html#term-iterable)`of`[array_like](https://numpy.org/doc/stable/glossary.html#term-array_like), `optional`

One timestamp per element (numbers or datetimes; datetimes are stored as seconds since the Unix epoch).

**ids**[sequence](https://docs.python.org/3/glossary.html#term-sequence), `optional`

Identifiers of the sequences (case ids); default `0..n-1`.

**attributes**[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), `optional`

One row per sequence (group, outcome, …).

**labels**`mapping`, `optional`

Display names of the items, used by every table and figure.

**name**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Examples

```
>>> db = SequenceDatabase(["abc", "acd", "bcd"])
>>> db.n_sequences, db.alphabet
(3, ['a', 'b', 'c', 'd'])
>>> db.support("a c")
2

```

propertyalphabet

Sorted list of the distinct items.

contains(*pattern*, *constraints=None*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.contains)

Boolean array: which sequences contain the pattern.

describe()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.describe)

`stats()` as a one-column table (handy in notebooks).

filter(*min_length=None*, *max_length=None*, *contains=None*, ***constraints*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.filter)

Sequences with length in a range and/or containing a pattern.

classmethodfrom_event_log(*df*, *case='case'*, *activity='activity'*, *timestamp=None*, *group_simultaneous=False*, *attributes=None*, *labels=None*, *name=None*, *sort=True*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.from_event_log)

Build sequences from a long event table (one row per event).

Parameters:

**df**[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)

**case, activity**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Columns of the case (sequence) identifier and of the item.

**timestamp**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Column used to order the events of a case (stable sort) and stored as the element timestamps. Without it the row order is kept.

**group_simultaneous**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Events of a case with equal timestamps form one itemset.

**attributes**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Case-level columns copied (first value per case) into `attributes`.

**sort**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Order the events of a case by `timestamp` (stable). With `False` the row order is kept and the timestamps are only attached.

Examples

```
>>> log = pd.DataFrame({"case": [1, 1, 2], "activity": ["a", "b", "a"]})
>>> SequenceDatabase.from_event_log(log).n_sequences
2

```

classmethodfrom_pm4py(*log*, *case='case:concept:name'*, *activity='concept:name'*, *timestamp='time:timestamp'*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.from_pm4py)

Convert a pm4py event log (`EventLog` or the pm4py pandas format).

classmethodfrom_spmf(*path*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.from_spmf)

Read a sequence database in SPMF format (see [`spmviz.io.read_spmf()`](https://complexsystemsintelligence.github.io/spmviz/api/generated/spmviz.io.read_spmf.html#spmviz.io.read_spmf)).

classmethodfrom_strings(*strings*, *sep=None*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.from_strings)

Each string is a sequence; `sep=None` splits into characters, otherwise on `sep`.

Examples

```
>>> SequenceDatabase.from_strings(["wake shower coffee"], sep=" ")[0]
(('wake',), ('shower',), ('coffee',))

```

classmethodfrom_wide(*df*, *columns=None*, *collapse=False*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.from_wide)

State sequences stored in columns (one row per sequence, as in TraMineR).

Missing values end a sequence. With `collapse=True` runs of the same state become one element (the *distinct successive states* view).

propertyis_simple

True when every element holds a single item.

item_frequency()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.item_frequency)

Number of occurrences of each item.

item_support()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.item_support)

Number of sequences containing each item, sorted decreasingly.

label(*item*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.label)

Display name of an item.

propertylengths

Number of elements of every sequence.

map_items(*mapping*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.map_items)

Rename items with a dict or a function (e.g. to merge similar events).

pattern(*p*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.pattern)

Resolve a pattern written with the items, their string form or their labels.

Examples

```
>>> db = SequenceDatabase([[1, 2], [2, 3]], labels={1: "login", 2: "search", 3: "buy"})
>>> db.pattern("login -> search"), db.pattern("2 3")
(((1,), (2,)), ((2,), (3,)))

```

sample(*n*, *random_state=None*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.sample)

Random sample of `n` sequences without replacement.

propertysequences

The sequences as tuples of itemsets.

split(*by*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.split)

Split by an attribute column (or an array of group labels) into a dict of databases.

stats()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.stats)

Summary statistics (the columns of the benchmark tables in the literature).

subset(*idx*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.subset)

A new database with the selected sequences (ids, times and attributes follow).

support(*pattern*, *constraints=None*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.support)

Number of sequences that contain the pattern.

to_event_log(*case='case'*, *activity='activity'*, *timestamp='timestamp'*)[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.to_event_log)

Long event table: one row per item (elements keep a shared position/timestamp).

to_lists()[[source]](https://complexsystemsintelligence.github.io/spmviz/_modules/spmviz/data.html#SequenceDatabase.to_lists)

Plain Python lists: items for simple databases, lists of itemsets otherwise.
