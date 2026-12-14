from collections.abc import Sequence
from dataclasses import dataclass

from .routing import Adjacency


@dataclass(frozen=True)
class Comparison:
    distance: int
    best: int
    best_path: tuple[int, ...]
    delta: int
    ratio: float | None
    rank: int | None
    elapsed: int
    delay: int
    loop: bool


def compare(g: Adjacency, path: Sequence[int], timestamps: Sequence[int], k: int = 10) -> Comparison:
    # TODO: Require one timestamp per station and use the same graph as verification.
    # TODO: Compute D, D*, delta, D/D* (undefined at D*=0), A and the signed residual A-D.
    # TODO: Find the exact path in the first k simple paths. Use None for unavailable ranks.
    # TODO: Preserve loop information independently of D and rank. A zero delta denotes optimality.
    raise NotImplementedError
