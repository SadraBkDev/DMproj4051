from pathlib import Path

import pytest

from metrocrypt.crypto.keys import generate_keys
from metrocrypt.metro.graph import load_graph
from metrocrypt.sim.journey import run_journey


MAP = Path(__file__).resolve().parents[1] / "data" / "tehran_metro.json"
M1 = {"edges": [[1, 2, 3], [2, 4, 4], [1, 3, 2], [3, 4, 7]]}
M2 = {"edges": [*M1["edges"], [2, 3, 1], [4, 5, 5]]}
MESSAGE = "Hello, Mohsen."


@pytest.fixture
def m1():
    return load_graph(M1)


@pytest.fixture
def m2():
    return load_graph(M2)


@pytest.fixture(scope="session")
def tehran():
    return load_graph(MAP)


@pytest.fixture
def journey(m1):
    keys = generate_keys(m1)
    return m1, keys, run_journey(m1, keys, [1, 2, 4], MESSAGE)
