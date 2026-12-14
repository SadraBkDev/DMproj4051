from dataclasses import replace
from itertools import islice, pairwise
import json

import networkx as nx
import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from metrocrypt.metro.compare import compare
from metrocrypt.metro.graph import ClosureNotice, apply_closure, load_graph
from metrocrypt.metro.routing import bfs, bridges, dijkstra, has_loop, k_shortest_paths, path_time


@pytest.mark.parametrize("weight", [0, -1, 2.5, 2.0, True, "2", None])
def test_weight_must_be_a_positive_integer(weight):
    with pytest.raises(ValueError):
        load_graph({"edges": [[1, 2, weight]]})


@pytest.mark.parametrize("code", [0, 65535, -1, 65536, True, "2"])
def test_code_must_fit_an_unreserved_unsigned_short(code):
    with pytest.raises(ValueError):
        load_graph({"edges": [[1, code, 3]]})


@pytest.mark.parametrize("edges", [
    [[1, 1, 2]],
    [[1, 2, 3], [2, 1, 4]],
    [[1, 3, 4]],
    [[1, 2]],
    [[1, 2, 3, 4]],
])
def test_invalid_edge_rows_are_rejected(edges):
    with pytest.raises(ValueError):
        load_graph({"stations": [1, 2], "edges": edges})


def test_file_input_and_isolated_station(tmp_path):
    path = tmp_path / "numbered.json"
    path.write_text(json.dumps({"stations": [1, 2, 65534], "edges": [[1, 2, 9]]}), encoding="utf-8")
    graph = load_graph(path)
    assert graph[1][2] == graph[2][1] == 9
    assert graph[65534] == {}
    assert graph.resolve("65534") == 65534
    assert dijkstra(graph, 1, 65534) is None
    assert bfs(graph, 1, 65534) is None
    assert k_shortest_paths(graph, 1, 65534, 3) == []
    assert dijkstra(graph, 65534, 65534) == (0, [65534])


def test_dijkstra_and_forbidden_spurs(m1):
    assert dijkstra(m1, 1, 4) == (7, [1, 2, 4])
    assert dijkstra(m1, 4, 1) == (7, [4, 2, 1])
    assert dijkstra(m1, 1, 4, banned_edges=[(2, 4)]) == (9, [1, 3, 4])
    assert dijkstra(m1, 1, 4, banned_nodes=[2]) == (9, [1, 3, 4])
    assert dijkstra(m1, 1, 4, banned_nodes=[2, 3]) is None
    assert dijkstra(m1, 1, 4, banned_nodes=[4]) is None


def test_path_time_and_loop_detection(m1):
    assert path_time(m1, [1]) == 0
    assert path_time(m1, [1, 2, 1, 2, 4]) == 13
    assert has_loop([1, 2, 1, 2, 4])
    assert not has_loop([1, 3, 4])
    for route in ([], [999], [1, 4]):
        with pytest.raises(ValueError):
            path_time(m1, route)


def test_weighted_and_minimum_hop_routes_can_differ():
    graph = load_graph({"edges": [[1, 4, 20], [1, 2, 2], [2, 3, 2], [3, 4, 2]]})
    assert bfs(graph, 1, 4) == [1, 4]
    assert dijkstra(graph, 1, 4) == (6, [1, 2, 3, 4])


def test_yen_orders_unique_simple_routes_and_keeps_equal_costs(m2):
    routes = k_shortest_paths(m2, 1, 4, 10)
    assert [time for time, _ in routes] == [7, 7, 9, 11]
    assert {tuple(path) for _, path in routes} == {
        (1, 2, 4), (1, 3, 2, 4), (1, 3, 4), (1, 2, 3, 4),
    }
    assert k_shortest_paths(m2, 1, 4, 2) == routes[:2]
    assert k_shortest_paths(m2, 1, 4, 0) == []


def test_tarjan_traverses_disconnected_components(m1, m2):
    assert bridges(m1) == []
    assert bridges(m2) == [(4, 5)]
    graph = load_graph({"stations": [1, 2, 3, 4, 5, 6], "edges": [[1, 2, 2], [3, 4, 3], [4, 5, 4]]})
    assert set(bridges(graph)) == {(1, 2), (3, 4), (4, 5)}


def test_rank_outside_top_k_and_zero_denominator(m1):
    other = compare(m1, [1, 3, 4], [1000, 1002, 1009], k=1)
    assert (other.best, other.distance, other.delta, other.rank) == (7, 9, 2, None)
    assert other.ratio == pytest.approx(9 / 7)
    same = compare(m1, [1], [1000])
    assert (same.best, same.distance, same.delta, same.ratio, same.rank) == (0, 0, 0, None, 1)
    with pytest.raises(ValueError):
        compare(m1, [1, 2], [1000])


def test_supplied_map_station_line_vertices_and_planned_stop(tehran):
    assert len(tehran) == 160
    assert sum(map(len, tehran.values())) == 2 * 171
    one = tehran.resolve("darvazeh-dowlat@1")
    four = tehran.resolve("darvazeh-dowlat@4")
    assert one != four
    assert tehran[one][four] == tehran[four][one] == 60
    assert tehran.resolve("tajrish") == tehran.resolve("tajrish@1")
    with pytest.raises(ValueError):
        tehran.resolve("darvazeh-dowlat")
    with pytest.raises(ValueError):
        tehran.resolve("vavan@1")
    a = tehran.resolve("shahr-e-aftab@1")
    b = tehran.resolve("imam-khomeini-airport@1")
    assert tehran[a][b] == 300 + 280


def test_tehran_reference_routes_and_bridges(tehran):
    src = tehran.resolve("darvazeh-dowlat@1")
    dst = tehran.resolve("meydan-e-horr@2")
    reference = nx.Graph()
    reference.add_nodes_from(tehran)
    reference.add_weighted_edges_from((a, b, w) for a, neighbors in tehran.items()
                                      for b, w in neighbors.items() if a < b)
    expected_routes = list(islice(nx.shortest_simple_paths(reference, src, dst, weight="weight"), 8))
    expected_times = [sum(reference[a][b]["weight"] for a, b in pairwise(path))
                      for path in expected_routes]
    actual = k_shortest_paths(tehran, src, dst, 8)
    assert [cost for cost, _ in actual] == expected_times
    assert expected_times[:3] == [705, 805, 870]
    assert set(bridges(tehran)) == {tuple(sorted(edge)) for edge in nx.bridges(reference)}


def test_05_18_closure_authentication_and_copy(m1):
    control = Ed25519PrivateKey.generate()
    outsider = Ed25519PrivateKey.generate()
    notice = ClosureNotice.issue(4, 2, control)
    for invalid in (ClosureNotice.issue(2, 4, outsider), replace(notice, a=3)):
        with pytest.raises(ValueError):
            apply_closure(m1, invalid, control.public_key())
        assert dijkstra(m1, 1, 4) == (7, [1, 2, 4])
    result = apply_closure(m1, notice, control.public_key())
    assert result.stations == m1.stations
    assert 4 not in result[2] and 2 not in result[4]
    assert m1[2][4] == 4
    assert dijkstra(result, 1, 4) == (9, [1, 3, 4])
    with pytest.raises(ValueError):
        apply_closure(result, notice, control.public_key())
