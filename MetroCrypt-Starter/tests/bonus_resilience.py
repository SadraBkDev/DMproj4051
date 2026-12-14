"""Optional acceptance tests. Run with python -m pytest -q tests/bonus_resilience.py."""

import pytest

from metrocrypt.metro.graph import load_graph
from metrocrypt.metro.routing import bridges, path_time
from metrocrypt.metro.resilience import (
    FailureAnalysis,
    ResilienceSearch,
    are_edge_disjoint,
    evaluate_single_failure,
    find_resilient_pair,
)


@pytest.fixture
def shared_station():
    return load_graph({"edges": [
        [1, 2, 1], [2, 5, 1], [1, 3, 2], [3, 5, 2],
        [5, 6, 1], [6, 9, 1], [5, 7, 2], [7, 9, 2],
    ]})


TIED_BRANCHES = [[1, 2, 1], [2, 9, 1], [1, 3, 1], [3, 9, 1], [1, 4, 1], [4, 9, 1]]


def test_edge_disjoint_paths(m1):
    assert are_edge_disjoint(m1, [1, 2, 4], (1, 3, 4)) is True


def test_shared_edge(m2):
    assert are_edge_disjoint(m2, [1, 2, 4], [1, 3, 2, 4]) is False


def test_reversed_shared_edge(m2):
    assert are_edge_disjoint(m2, [1, 2, 3, 4], [1, 3, 2, 4]) is False


def test_identical_paths(m1):
    assert are_edge_disjoint(m1, [1, 2, 4], [1, 2, 4]) is False


def test_shared_intermediate_station(shared_station):
    assert are_edge_disjoint(shared_station, [1, 2, 5, 6, 9], [1, 3, 5, 7, 9]) is True


def test_m1_pair(m1):
    assert find_resilient_pair(m1, 1, 4, 5) == ResilienceSearch(
        2, ((7, [1, 2, 4]), (9, [1, 3, 4]))
    )


def test_m2_first_two_shortest_do_not_form_a_pair(m2):
    assert find_resilient_pair(m2, 1, 4, 2) == ResilienceSearch(2, None)


def test_m2_third_candidate_enables_a_pair(m2):
    assert find_resilient_pair(m2, 1, 4, 3) == ResilienceSearch(
        3, ((7, [1, 2, 4]), (9, [1, 3, 4]))
    )


def test_minimizes_total_time():
    graph = load_graph({"edges": [
        [1, 2, 1], [2, 9, 1], [1, 3, 2], [3, 9, 2], [1, 4, 3], [4, 9, 3],
    ]})
    assert find_resilient_pair(graph, 1, 9, 3) == ResilienceSearch(
        3, ((2, [1, 2, 9]), (4, [1, 3, 9]))
    )


def test_equal_total_prefers_smaller_maximum_time(shared_station):
    assert find_resilient_pair(shared_station, 1, 9, 4) == ResilienceSearch(
        4, ((6, [1, 2, 5, 7, 9]), (6, [1, 3, 5, 6, 9]))
    )


def test_equal_times_use_station_codes():
    expected = ResilienceSearch(3, ((2, [1, 2, 9]), (2, [1, 3, 9])))
    for edges in (TIED_BRANCHES, list(reversed(TIED_BRANCHES))):
        graph = load_graph({"edges": edges})
        assert find_resilient_pair(graph, 1, 9, 3) == expected


def test_bottleneck_bridge(m2):
    assert find_resilient_pair(m2, 1, 5, 10) == ResilienceSearch(4, None)


def test_disconnected_endpoints():
    graph = load_graph({"stations": [1, 2, 3], "edges": [[1, 2, 1]]})
    assert find_resilient_pair(graph, 1, 3, 4) == ResilienceSearch(0, None)


def test_one_candidate(m1):
    graph = load_graph({"edges": [[1, 2, 7]]})
    assert find_resilient_pair(graph, 1, 2, 4) == ResilienceSearch(1, None)
    assert find_resilient_pair(m1, 1, 4, 1) == ResilienceSearch(1, None)


def test_invalid_search_inputs(m1):
    for src, dst, k in (
        (999, 4, 2), (1, 999, 2), (1, 1, 2), (True, 4, 2), (1, "4", 2),
        (0, 4, 2), (1, 4, 0), (1, 4, -1), (1, 4, True), (1, 4, 2.0),
    ):
        with pytest.raises(ValueError):
            find_resilient_pair(m1, src, dst, k)


def test_invalid_paths_and_failures(m1, m2):
    primary = [1, 2, 4]
    backup = [1, 3, 4]
    for invalid in (
        [], [1], [1, 2, 1, 3, 4], [1, 999, 4], [1, 4], [4, 3, 1], [2, 4],
        [True, 3, 4],
    ):
        with pytest.raises(ValueError):
            are_edge_disjoint(m1, primary, invalid)
        with pytest.raises(ValueError):
            evaluate_single_failure(m1, primary, invalid, (1, 2))
    with pytest.raises(ValueError):
        evaluate_single_failure(m2, primary, [1, 3, 2, 4], (1, 2))
    for edge in ((1, 4), (1, 1), (1, 999), (True, 2)):
        with pytest.raises(ValueError):
            evaluate_single_failure(m1, primary, backup, edge)


def test_failure_on_primary_in_reverse_orientation(m1):
    assert evaluate_single_failure(m1, [1, 2, 4], [1, 3, 4], (4, 2)) == FailureAnalysis(
        False, True, (9, [1, 3, 4])
    )


def test_failure_on_backup(m1):
    assert evaluate_single_failure(m1, [1, 2, 4], [1, 3, 4], (3, 4)) == FailureAnalysis(
        True, False, (7, [1, 2, 4])
    )


def test_failure_outside_pair_and_graph_preservation(m2):
    adjacency = {node: dict(neighbors) for node, neighbors in m2.items()}
    stations, codes = dict(m2.stations), dict(m2.codes)
    assert evaluate_single_failure(m2, [1, 2, 4], [1, 3, 4], (2, 3)) == FailureAnalysis(
        True, True, (7, [1, 2, 4])
    )
    assert m2 == adjacency
    assert m2.stations == stations
    assert m2.codes == codes

    tied = load_graph({"edges": TIED_BRANCHES})
    assert evaluate_single_failure(tied, [1, 3, 9], [1, 2, 9], (1, 4)) == FailureAnalysis(
        True, True, (2, [1, 2, 9])
    )


def test_tehran_tajrish_approach_has_one_route(tehran):
    source = tehran.resolve("tajrish@1")
    destination = tehran.resolve("shahid-sadr@1")
    intermediate = tehran.resolve("gheytariyeh@1")
    assert tuple(sorted((source, intermediate))) in bridges(tehran)
    assert path_time(tehran, [source, intermediate, destination]) == 270
    assert find_resilient_pair(tehran, source, destination, 8) == ResilienceSearch(1, None)


def test_tehran_emam_khomeini_to_darvazeh_dowlat(tehran):
    resolve = tehran.resolve
    src, dst = resolve("emam-khomeini@1"), resolve("darvazeh-dowlat@1")
    primary = [src, resolve("sadi@1"), dst]
    backup = [src, *map(resolve, (
        "emam-khomeini@2", "mellat@2", "baharestan@2", "darvazeh-shemiran@2",
        "darvazeh-shemiran@4", "darvazeh-dowlat@4",
    )), dst]
    assert find_resilient_pair(tehran, src, dst, 2) == ResilienceSearch(
        2, ((230, primary), (700, backup))
    )


def test_tehran_shademan_to_towhid_survives_transfer_failure(tehran):
    resolve = tehran.resolve
    src, dst = resolve("shademan@2"), resolve("towhid@4")
    transfer = resolve("shademan@4")
    primary = [src, transfer, dst]
    backup = [src, *map(resolve, ("navab@2", "navab@7", "towhid@7")), dst]
    assert find_resilient_pair(tehran, src, dst, 2) == ResilienceSearch(
        2, ((165, primary), (320, backup))
    )
    assert evaluate_single_failure(tehran, primary, backup, (transfer, src)) == FailureAnalysis(
        False, True, (320, backup)
    )


def test_tehran_amir_kabir_to_beryanak_needs_third_candidate(tehran):
    resolve = tehran.resolve
    src, dst = resolve("amir-kabir@6"), resolve("beryanak@7")
    primary = [src, *map(resolve, (
        "hefdah-e-shahrivar@6", "hefdah-e-shahrivar@7", "meydan-e-ghiyam@7",
        "mowlavi@7", "mohammadiyeh@7", "mahdiyeh@7", "helal-ahmar@7",
    )), dst]
    backup = [src, *map(resolve, (
        "meydan-e-shohada@6", "meydan-e-shohada@4", "darvazeh-shemiran@4",
        "darvazeh-dowlat@4", "ferdowsi@4", "teatr-e-shahr@4", "enghelab@4",
        "towhid@4", "towhid@7", "navab@7", "roudaki@7", "komeyl@7",
    )), dst]
    assert find_resilient_pair(tehran, src, dst, 2) == ResilienceSearch(2, None)
    assert find_resilient_pair(tehran, src, dst, 3) == ResilienceSearch(
        3, ((980, primary), (1455, backup))
    )
