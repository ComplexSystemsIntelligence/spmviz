"""Data sets: bundled examples, synthetic generators and benchmark fetchers.

===============================  ================================================================
loader                           contents
===============================  ================================================================
:func:`load_prefixspan_example`  the 4-sequence textbook example of PrefixSpan (itemsets)
:func:`load_agrawal_srikant`     the 5-customer example of Agrawal & Srikant (1995)
:func:`load_melodies`            13 public-domain melodies as note sequences
:func:`load_chess_openings`      synthetic games from a 33-line opening book
:func:`load_clickstream`         UWV click sessions (BPI Challenge 2016), used by Bántay & Abonyi
:func:`load_alarm_log`           alarm/operator-action log of an alkylation plant, Bántay & Abonyi
:func:`make_daily_routines`      everyday routines of three personas
:func:`make_customer_journeys`   web-shop journeys (mobile vs desktop)
:func:`make_alarm_cascades`      interleaved alarm cascades of parallel sub-processes
:func:`make_planted_patterns`    random sequences with planted patterns
:func:`make_quest`               IBM Quest-style sequences of itemsets
:func:`fetch_spmf`               BIBLE, BMS1, BMS2, FIFA, KOSARAK10K, LEVIATHAN, MSNBC, SIGN, BIKE
===============================  ================================================================
"""

from ._bundled import (
    load_agrawal_srikant,
    load_alarm_log,
    load_chess_openings,
    load_clickstream,
    load_melodies,
    load_prefixspan_example,
)
from .fetch import SPMF_BENCHMARKS, benchmark_table, fetch_spmf, get_data_home
from .generators import (
    make_alarm_cascades,
    make_customer_journeys,
    make_daily_routines,
    make_planted_patterns,
    make_quest,
)

__all__ = [
    "SPMF_BENCHMARKS",
    "benchmark_table",
    "fetch_spmf",
    "get_data_home",
    "load_agrawal_srikant",
    "load_alarm_log",
    "load_chess_openings",
    "load_clickstream",
    "load_melodies",
    "load_prefixspan_example",
    "make_alarm_cascades",
    "make_customer_journeys",
    "make_daily_routines",
    "make_planted_patterns",
    "make_quest",
]
