from collections.abc import Iterator
from pathlib import Path

from ..crypto.keys import Keys
from ..metro.graph import Graph
from .verifier import Report


SCENARIOS = (
    "normal", "alternative", "equal-time", "loop", "closure", "delay",
    "changed-time", "changed-next", "missing-stamp", "missing-last", "reordered-stamps",
    "invalid-stamp", "changed-message", "changed-tag", "replay", "nonadjacent",
    "impossible-time", "invalid-closure",
)


def simulate(g: Graph, keys: Keys, src: int, dst: int, message: str, scenario: str = "normal",
             *, k: int = 10, tolerance: int = 1, close_edge: tuple[int, int] | None = None,
             passport_json: Path | None = None) -> Iterator[Report]:
    # TODO: Choose the requested route using Dijkstra and Yen, including a distinct equal-time route.
    # TODO: Construct the loop and delayed journeys with valid stamps and signed times.
    # TODO: Verify closure notices and use the updated graph for both the journey and comparison.
    # TODO: Use a new local passport for each record/header corruption in scenarios 07-14.
    # TODO: Deliver the same wire bytes twice with one receiver cache for replay.
    # TODO: Check signed fixture records against the receiver graph for scenarios 16 and 17.
    # TODO: Surface an invalid closure notice as a rejected operation without changing the map.
    # TODO: Optionally export the transmitted bytes, then pass the packet through receive.
    raise NotImplementedError
