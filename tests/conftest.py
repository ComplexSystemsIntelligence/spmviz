import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402

import spmviz as sv  # noqa: E402


@pytest.fixture(autouse=True)
def _close_figures():
    yield
    plt.close("all")


@pytest.fixture(scope="session")
def small_db():
    return sv.SequenceDatabase(["abcd", "abce", "abd", "acd", "bcd", "abcab"])


@pytest.fixture(scope="session")
def cascades():
    return sv.datasets.make_alarm_cascades(200, random_state=3)


@pytest.fixture(scope="session")
def routines():
    return sv.datasets.make_daily_routines(120, random_state=2)


@pytest.fixture(scope="session")
def ps_cascades(cascades):
    return sv.mine(cascades, 0.08, max_length=4)


@pytest.fixture(scope="session")
def ps_routines(routines):
    return sv.mine(routines, 0.35, max_gap=2, max_length=5)
