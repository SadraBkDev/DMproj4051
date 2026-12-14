import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

import metrocrypt
from metrocrypt.crypto.chain import deserialize_json
from metrocrypt.crypto.keys import load_public_keys
from metrocrypt.metro.graph import load_graph


ROOT = Path(metrocrypt.__file__).resolve().parents[1]
TEHRAN = Path(__file__).resolve().parents[1] / "data" / "tehran_metro.json"


def run_cli(*args):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run([sys.executable, "-B", *args], cwd=ROOT, env=env,
                          capture_output=True, encoding="utf-8", timeout=30)


@pytest.fixture
def numbered_file(tmp_path):
    path = tmp_path / "m1.json"
    path.write_text(json.dumps({"edges": [[1, 2, 3], [2, 4, 4], [1, 3, 2], [3, 4, 7]]}),
                    encoding="utf-8")
    return str(path)


@pytest.mark.parametrize("scenario,status,fragments", [
    ("normal", "VALID-SHORTEST", ["D* = 7", "rank = 1", "1 -> 2 -> 4"]),
    ("alternative", "VALID-ALTERNATIVE", ["D* = 7", "delta = +2", "rank = 2", "1 -> 3 -> 4"]),
    ("loop", "VALID-ALTERNATIVE", ["delta = +6", "loop"]),
    ("delay", "VALID-SHORTEST", ["13 s", "20 s", "delay"]),
])
def test_cli_valid_route_reports(numbered_file, scenario, status, fragments):
    response = run_cli("main.py", "--graph", numbered_file, "--from", "1", "--to", "4",
                       "--scenario", scenario, "--message", "CLI sample")
    assert response.returncode == 0, response.stderr
    assert status in response.stdout and "CLI sample" in response.stdout
    assert all(fragment in response.stdout for fragment in fragments)


def test_cli_closure_uses_the_updated_map(numbered_file):
    response = run_cli("main.py", "--graph", numbered_file, "--from", "1", "--to", "4",
                       "--scenario", "closure", "--close-edge", "2", "4")
    assert response.returncode == 0, response.stderr
    assert "VALID-SHORTEST" in response.stdout
    assert "1 -> 3 -> 4" in response.stdout and "D* = 9" in response.stdout


def test_cli_tampered_passport_prints_all_errors_without_plaintext(numbered_file):
    response = run_cli("main.py", "--graph", numbered_file, "--from", "1", "--to", "4",
                       "--scenario", "changed-time", "--message", "PRIVATE SAMPLE TEXT")
    assert response.returncode == 1, response.stderr
    assert "REJECTED" in response.stdout
    assert "bad_sig(2)" in response.stdout and "broken_link(3)" in response.stdout
    assert "first affected record: 2" in response.stdout
    assert "Findings : 2" in response.stdout
    assert "PRIVATE SAMPLE TEXT" not in response.stdout


def test_cli_replay_reports_the_first_delivery_and_rejects_the_second(numbered_file):
    response = run_cli("main.py", "--graph", numbered_file, "--from", "1", "--to", "4",
                       "--scenario", "replay", "--message", "Only once")
    assert response.returncode == 1
    assert response.stdout.index("VALID-SHORTEST") < response.stdout.index("REJECTED")
    assert "replay" in response.stdout and response.stdout.count("Only once") == 1


@pytest.mark.parametrize("extra", [
    ("--from", "99", "--to", "4"),
    ("--from", "1"),
    ("--from", "1", "--to", "4", "--k", "0"),
    ("--from", "1", "--to", "4", "--tolerance", "-1"),
])
def test_cli_returns_input_error_without_a_traceback(numbered_file, extra):
    response = run_cli("main.py", "--graph", numbered_file, *extra)
    assert response.returncode == 2
    assert "Traceback" not in response.stderr
    assert "REJECTED" not in response.stdout


def test_cli_tehran_route_and_public_exports(tmp_path):
    public_path = tmp_path / "public.json"
    passport_path = tmp_path / "passport.json"
    response = run_cli("-m", "metrocrypt", "passport",
                       "--from", "tajrish@1", "--to", "shahid-sadr@1",
                       "--public-keys", str(public_path), "--passport-json", str(passport_path))
    assert response.returncode == 0, response.stderr
    assert "D* = 270" in response.stdout
    directory = load_public_keys(public_path)
    passport = deserialize_json(passport_path.read_text(encoding="utf-8"))
    graph = load_graph(TEHRAN)
    assert [graph.stations[record.station].label for record in passport.records] == [
        "tajrish@1", "gheytariyeh@1", "shahid-sadr@1",
    ]
    assert {record.station for record in passport.records} <= directory.stations.keys()
    assert set(json.loads(public_path.read_text(encoding="utf-8"))) == {"ali", "mohsen", "stations", "control"}


def test_cli_utf8_message_roundtrip(numbered_file):
    message = "\u0633\u0644\u0627\u0645 \u0645\u062d\u0633\u0646"
    result = run_cli("main.py", "--graph", numbered_file, "--from", "1", "--to", "4", "--message", message)
    assert result.returncode == 0, result.stderr
    assert message in result.stdout
