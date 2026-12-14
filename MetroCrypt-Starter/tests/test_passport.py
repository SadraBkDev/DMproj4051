from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from metrocrypt.crypto.chain import header_hash, record_hash, serialize
from metrocrypt.crypto.keys import generate_keys
from metrocrypt.metro.graph import ClosureNotice, apply_closure, load_graph
from metrocrypt.sim import attacks, verifier
from metrocrypt.sim.journey import create_passport, run_journey
from metrocrypt.sim.scenarios import simulate
from metrocrypt.sim.station import forward
from metrocrypt.sim.verifier import REJECTED, VALID_ALTERNATIVE, VALID_SHORTEST, receive


MESSAGE = "Hello, Mohsen."
FA_MESSAGE = "\u0633\u0644\u0627\u0645 \u0645\u062d\u0633\u0646"


def deliver(packet, keys, graph, seen=None, **options):
    if seen is None:
        seen = set()
    return receive(serialize(packet), keys.mohsen.exchange, keys.public, graph, seen, **options)


def findings(report):
    return {str(error) for error in report.errors}


@pytest.mark.parametrize("route,times,status,distance,delta,elapsed,delay,rank,loop", [
    pytest.param([1, 2, 4], [1000, 1003, 1007], VALID_SHORTEST, 7, 0, 7, 0, 1, False, id="01-normal"),
    pytest.param([1, 3, 4], [1000, 1002, 1009], VALID_ALTERNATIVE, 9, 2, 9, 0, 2, False, id="02-alternative"),
    pytest.param([1, 2, 1, 2, 4], [1000, 1003, 1006, 1009, 1013],
                 VALID_ALTERNATIVE, 13, 6, 13, 0, None, True, id="04-loop"),
    pytest.param([1, 2, 4], [1000, 1003, 1020], VALID_SHORTEST, 7, 0, 20, 13, 1, False, id="06-delay"),
])
def test_valid_journeys(m1, route, times, status, distance, delta, elapsed, delay, rank, loop):
    keys = generate_keys(m1)
    packet = run_journey(m1, keys, route, MESSAGE, timestamps=times)
    seen = set()
    report = deliver(packet, keys, m1, seen)
    assert (report.status, report.path, report.message) == (status, tuple(route), MESSAGE)
    assert report.errors == ()
    assert [record.t_i for record in packet.records] == times
    result = report.comparison
    assert (result.distance, result.best, result.delta) == (distance, 7, delta)
    assert (result.elapsed, result.delay, result.rank, result.loop) == (elapsed, delay, rank, loop)
    assert result.ratio == pytest.approx(distance / 7)
    assert seen == {packet.header.msg_id}


def test_03_distinct_equal_time_route_is_shortest(m2):
    keys = generate_keys(m2)
    took = [1, 3, 2, 4]
    report = deliver(run_journey(m2, keys, took, MESSAGE), keys, m2)
    assert (report.status, report.path) == (VALID_SHORTEST, tuple(took))
    assert (report.comparison.distance, report.comparison.best, report.comparison.delta) == (7, 7, 0)
    assert report.comparison.rank in (1, 2)
    selected, = simulate(m2, keys, 1, 4, MESSAGE, "equal-time")
    assert selected.status == VALID_SHORTEST
    assert selected.path != selected.comparison.best_path


def test_05_closure_controls_routing_and_verification(journey):
    graph, keys, original = journey
    notice = ClosureNotice.issue(2, 4, keys.control)
    closed = apply_closure(graph, notice, keys.public.control)
    result, = simulate(graph, keys, 1, 4, MESSAGE, "closure", close_edge=(2, 4))
    assert (result.status, result.path, result.comparison.distance, result.comparison.best) == (
        VALID_SHORTEST, (1, 3, 4), 9, 9,
    )
    old_route = deliver(original, keys, closed)
    assert (old_route.status, old_route.message) == (REJECTED, None)
    assert findings(old_route) == {"no_edge(3)"}
    detour = run_journey(closed, keys, [1, 3, 4], MESSAGE)
    assert deliver(detour, keys, graph).status == VALID_ALTERNATIVE
    assert deliver(detour, keys, closed).status == VALID_SHORTEST


def replace_stamp(packet, index, **changes):
    updated = replace(packet.records[index], **changes)
    return replace(packet, records=packet.records[:index] + (updated,) + packet.records[index + 1:])


def wrong_stamp_key(packet):
    signature = Ed25519PrivateKey.generate().sign(record_hash(packet.records[1]))
    return replace_stamp(packet, 1, sig_i=signature)


@pytest.mark.parametrize("mutate,expected,first_position", [
    pytest.param(lambda p: attacks.changed_timestamp(p, 1), {"bad_sig(2)", "broken_link(3)"},
                 2, id="07-time"),
    pytest.param(lambda p: replace_stamp(p, 1, next=3), {"bad_sig(2)", "broken_link(3)", "wrong_order(3)"},
                 2, id="08-next"),
    pytest.param(lambda p: attacks.remove_stamp(p, 1), {"broken_link(2)", "wrong_order(2)", "no_edge(2)"},
                 2, id="09-middle-removed"),
    pytest.param(lambda p: attacks.remove_stamp(p, 2), {"incomplete_path"},
                 2, id="10-last-removed"),
    pytest.param(lambda p: attacks.swap_stamps(p, 0, 1), {"broken_link(1)", "incomplete_path"},
                 1, id="11-reordered"),
    pytest.param(wrong_stamp_key, {"bad_sig(2)"}, 2, id="12-unknown-signing-key"),
    pytest.param(attacks.damaged_ciphertext, {"bad_sender_sig", "broken_link(1)"}, 1, id="13-ciphertext"),
    pytest.param(attacks.damaged_tag, {"bad_tag"}, None, id="14-tag"),
])
def test_corrupt_packets_are_rejected_without_claiming_replay_id(journey, mutate, expected, first_position):
    graph, keys, original = journey
    original_wire = serialize(original)
    seen = set()
    report = deliver(mutate(original), keys, graph, seen)
    assert report.status == REJECTED
    assert report.message is None and report.comparison is None
    assert report.first_bad_record == first_position
    for error in expected:
        assert error in (findings(report) if "(" in error else {entry.code for entry in report.errors})
    if expected in ({"bad_sig(2)", "broken_link(3)"}, {"bad_tag"}, {"bad_sig(2)"}):
        assert len(report.errors) == len(expected)
    assert not seen
    assert serialize(original) == original_wire
    assert deliver(original, keys, graph, seen).status == VALID_SHORTEST
    assert seen == {original.header.msg_id}


def test_15_the_same_binary_passport_is_accepted_once(journey):
    graph, keys, packet = journey
    seen = set()
    assert deliver(packet, keys, graph, seen).status == VALID_SHORTEST
    replay = deliver(packet, keys, graph, seen)
    assert replay.status == REJECTED and replay.message is None
    assert findings(replay) == {"replay"}
    other = run_journey(graph, keys, [1, 2, 4], MESSAGE)
    assert other.header.msg_id != packet.header.msg_id
    assert deliver(other, keys, graph, seen).status == VALID_SHORTEST


@pytest.mark.parametrize("test_edges,route,times,expected", [
    pytest.param([[1, 4, 7]], [1, 4], [1000, 1007], "no_edge(2)", id="16-signed-nonadjacent"),
    pytest.param([[1, 2, 1], [2, 4, 4]], [1, 2, 4], [1000, 1001, 1007], "bad_time(2)",
                 id="17-signed-impossible-time"),
])
def test_valid_signatures_do_not_make_invalid_hops_valid(m1, test_edges, route, times, expected):
    keys = generate_keys(m1)
    fixture_graph = load_graph({"edges": test_edges})
    packet = run_journey(fixture_graph, keys, route, MESSAGE, timestamps=times, tolerance=0)
    assert deliver(packet, keys, fixture_graph).status == VALID_SHORTEST
    report = deliver(packet, keys, m1)
    assert report.status == REJECTED and report.message is None
    assert findings(report) == {expected}


def test_receiver_keeps_scanning_and_never_opens_rejected_payload(journey, monkeypatch):
    graph, keys, packet = journey

    def unexpected_open(*args, **kwargs):
        pytest.fail("A rejected passport reached message decryption")

    monkeypatch.setattr(verifier, "open_message", unexpected_open)
    changed = attacks.changed_timestamp(packet, 0)
    changed = attacks.invalid_stamp_signature(changed, 2)
    seen = set()
    rejected = deliver(changed, keys, graph, seen)
    assert rejected.status == REJECTED
    assert findings(rejected) == {"bad_sig(1)", "broken_link(2)", "bad_sig(3)"}
    assert rejected.first_bad_record == 1
    assert rejected.message is None and not seen


def test_first_station_uses_header_hash_and_forwarding_preserves_the_prefix(journey):
    graph, keys, _ = journey
    header_only = create_passport(1, 4, 998, MESSAGE, keys.ali, keys.public.mohsen)
    prefix = forward(header_only, 1, keys.stations[1], 2, 1000, graph, keys.public)
    assert prefix.header == header_only.header and not header_only.records
    first, = prefix.records
    assert (first.i, first.prev, first.station, first.next) == (1, 0, 1, 2)
    assert first.h_prev == header_hash(prefix.header)
    keys.public.stations[1].verify(first.sig_i, record_hash(first))
    middle = forward(prefix, 2, keys.stations[2], 4, 1003, graph, keys.public)
    assert middle.records[:1] == prefix.records
    assert middle.records[-1].h_prev == record_hash(first)
    assert middle.header == prefix.header


@pytest.mark.parametrize("bad_step", ["changed-header", "wrong-station", "too-early", "wrong-end"])
def test_stations_refuse_invalid_forwarding(journey, bad_step):
    graph, keys, passport = journey
    prefix = replace(passport, records=passport.records[:1])
    arguments = {
        "changed-header": (attacks.damaged_ciphertext(prefix), 2, 4, 1003),
        "wrong-station": (prefix, 3, 4, 1003),
        "too-early": (prefix, 2, 4, 1001),
        "wrong-end": (prefix, 2, 65535, 1003),
    }
    incoming, station, next_code, stamp_time = arguments[bad_step]
    with pytest.raises(ValueError):
        forward(incoming, station, keys.stations[station], next_code, stamp_time, graph, keys.public)
    assert len(prefix.records) == len(incoming.records) == 1


def test_tolerance_boundary_preserves_signed_elapsed_and_wait(m1):
    keys = generate_keys(m1)
    packet = run_journey(m1, keys, [1, 2, 4], MESSAGE, timestamps=[1000, 1002, 1007])
    valid = deliver(packet, keys, m1)
    assert valid.status == VALID_SHORTEST and valid.comparison.elapsed == 7
    strict = deliver(packet, keys, m1, tolerance=0)
    assert findings(strict) == {"bad_time(2)"}
    both_at_boundary = run_journey(m1, keys, [1, 2, 4], MESSAGE, timestamps=[1000, 1002, 1005])
    accepted = deliver(both_at_boundary, keys, m1)
    assert accepted.status == VALID_SHORTEST
    assert (accepted.comparison.elapsed, accepted.comparison.delay) == (5, -2)


def test_empty_log_and_truncated_wire_are_distinct(journey):
    graph, keys, packet = journey
    seen = set()
    empty_log = deliver(replace(packet, records=()), keys, graph, seen)
    malformed = receive(serialize(packet)[:-1], keys.mohsen.exchange, keys.public, graph, seen)
    assert (empty_log.status, malformed.status) == (REJECTED, REJECTED)
    assert findings(empty_log) == {"incomplete_path"}
    assert findings(malformed) == {"malformed_packet"}
    assert not seen


def test_concurrent_replay_reservation_allows_one_delivery(journey):
    graph, keys, packet = journey
    seen = set()
    with ThreadPoolExecutor(max_workers=2) as workers:
        reports = list(workers.map(lambda _: deliver(packet, keys, graph, seen), range(2)))
    assert sorted(report.status for report in reports) == [REJECTED, VALID_SHORTEST]
    rejected = next(report for report in reports if report.status == REJECTED)
    assert findings(rejected) == {"replay"} and rejected.message is None
    assert seen == {packet.header.msg_id}


def test_utf8_sample_matches_the_proposal_477_bytes(m1):
    keys = generate_keys(m1)
    packet = run_journey(m1, keys, [1, 2, 4], FA_MESSAGE)
    wire = serialize(packet)
    assert int.from_bytes(wire[40:44], "big") == len(FA_MESSAGE.encode("utf-8")) == 17
    assert len(wire) == 124 + 17 + 3 * 112 == 477
    assert deliver(packet, keys, m1).message == FA_MESSAGE


def test_tehran_transfer_trip_binds_map_time_and_signatures(tehran):
    labels = [
        "darvazeh-dowlat@1", "sadi@1", "emam-khomeini@1", "emam-khomeini@2",
        "hasan-abad@2", "emam-ali-university@2", "meydan-e-horr@2",
    ]
    route = [tehran.resolve(label) for label in labels]
    keys = generate_keys(tehran)
    packet = run_journey(tehran, keys, route, MESSAGE)
    report = deliver(packet, keys, tehran)
    assert (report.status, report.path, report.message) == (VALID_SHORTEST, tuple(route), MESSAGE)
    assert report.comparison.distance == report.comparison.best == 705
    assert packet.records[3].t_i - packet.records[2].t_i == 60
    assert len(serialize(packet)) == 124 + len(MESSAGE.encode("utf-8")) + 7 * 112
    bad_time = deliver(attacks.changed_timestamp(packet, 3), keys, tehran)
    assert bad_time.status == REJECTED
    assert {"bad_sig(4)", "broken_link(5)"} <= findings(bad_time)
