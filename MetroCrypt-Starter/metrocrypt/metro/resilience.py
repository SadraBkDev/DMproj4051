"""Optional exercise on edge-disjoint routes and single-edge failures."""

from collections.abc import Sequence
from dataclasses import dataclass

from .routing import Adjacency, Route


@dataclass(frozen=True)
class ResilienceSearch:
    """Yen's candidate count and the selected (primary, backup) pair, if any."""

    candidate_count: int
    pair: tuple[Route, Route] | None


@dataclass(frozen=True)
class FailureAnalysis:
    """Availability in input order and the fastest surviving (seconds, path)."""

    primary_available: bool
    backup_available: bool
    fastest: Route


def are_edge_disjoint(g: Adjacency, first: Sequence[int], second: Sequence[int]) -> bool:
    """Test whether two loopless paths share an undirected edge.

    Both paths must contain at least two valid station codes and use existing
    hops from the same source to the same destination in that order. Raise
    ValueError for invalid paths. Shared vertices are allowed, and identical
    valid paths return False.
    """
    # TODO: Validate both paths using the existing path cost and loop conventions.
    # TODO: Compare the undirected edges, treating each hop and its reverse alike.
    raise NotImplementedError


def find_resilient_pair(g: Adjacency, src: int, dst: int, k: int) -> ResilienceSearch:
    """Select an edge-disjoint pair among up to k candidates returned by Yen.

    Minimize total nominal seconds, then the larger individual time. Within
    each pair order routes by (time, station-code sequence), primary first.
    Break remaining pair ties by the ordered pair of station-code sequences.

    Return the actual candidate count with pair=None for zero routes, one
    candidate, or multiple candidates without a feasible pair. The result
    describes only the candidates returned by Yen. Raise ValueError for
    unknown or identical endpoints, invalid station codes, or k other than
    a positive integer. Boolean values are invalid as codes or as k.
    """
    # TODO: Validate the request and obtain the candidate routes from Yen.
    # TODO: Select and order a feasible pair using the documented priorities.
    raise NotImplementedError


def evaluate_single_failure(g: Adjacency, primary: Sequence[int],
                            backup: Sequence[int], failed_edge: tuple[int, int]) -> FailureAnalysis:
    """Evaluate the two supplied routes after a hypothetical undirected failure.

    Raise ValueError unless the routes form a valid edge-disjoint pair and
    failed_edge names an existing edge with distinct endpoints. Either edge
    orientation is valid. The flags refer to the supplied routes. Pick the
    surviving route with the least nominal time measured on g, using the
    lexicographically smaller station-code sequence for equal times.
    The graph is read-only throughout the analysis.
    """
    # TODO: Validate the routes and failed edge against the original graph.
    # TODO: Report each route's availability and the fastest surviving route.
    raise NotImplementedError
