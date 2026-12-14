from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


DEFAULT_MAP = Path(__file__).resolve().parents[2] / "data" / "tehran_metro.json"
DEFAULT_TRANSFER_SECONDS = 60
NO_STATION = 0
END = 0xFFFF


@dataclass(frozen=True)
class Station:
    id: str
    name: str
    line: str | None = None

    @property
    def label(self) -> str:
        # TODO: Return the stable station_id@line label, or the bare ID for a numbered map.
        raise NotImplementedError


class Graph(dict[int, dict[int, int]]):
    def __init__(self, stations: Mapping[int, Station]):
        # TODO: Create an empty adjacency entry for each station, including isolated stations.
        # TODO: Build stations (code -> Station) and codes (label -> code) as separate indexes.
        raise NotImplementedError

    def add_edge(self, a: int, b: int, seconds: int) -> None:
        # TODO: Insert the matching positive weight in both adjacency entries.
        raise NotImplementedError

    def resolve(self, value: str) -> int:
        # TODO: Resolve a numeric code or a qualified station_id@line.
        # TODO: Resolve a bare ID only when there is one active vertex for that station.
        # TODO: Distinguish an unknown station from an ambiguous interchange.
        raise NotImplementedError


def station_code(value: int) -> int:
    # TODO: Accept strict integers 1..65534. Reserve 0 and 65535 for wire sentinels.
    raise NotImplementedError


def positive_seconds(value: int) -> int:
    # TODO: Reject zero, negative, floating-point, boolean and string weights.
    raise NotImplementedError


def load_graph(path: str | Path | Mapping = DEFAULT_MAP, *,
               transfer_seconds: int = DEFAULT_TRANSFER_SECONDS) -> Graph:
    # TODO: Validate the root object, station rows and edge arrays before building adjacency.
    # TODO: Support the proposal's [code, code, seconds] edges and optional isolated stations.
    # TODO: Validate Tehran IDs, line memberships, planned_lines and open/planned edge status.
    # TODO: Reject unknown endpoints, duplicate station IDs, self-edges and duplicate track pairs.
    # TODO: Remove planned tracks. Contract degree-two planned stops on open tracks, summing weights.
    # TODO: Assign numeric codes to active station-line pairs in station ID / numeric line order.
    # TODO: Connect all active vertices of an interchange with edges of transfer_seconds.
    # TODO: Reject a map with no active vertices and surface an actionable input error.
    raise NotImplementedError


@dataclass(frozen=True)
class ClosureNotice:
    a: int
    b: int
    signature: bytes

    def body(self) -> bytes:
        # TODO: Encode the sorted pair of station codes as two big-endian unsigned shorts.
        raise NotImplementedError

    @classmethod
    def issue(cls, a: int, b: int, key: Ed25519PrivateKey) -> "ClosureNotice":
        # TODO: Sign the canonical notice body with the control-centre key.
        raise NotImplementedError


def apply_closure(g: Graph, notice: ClosureNotice, control_public_key: Ed25519PublicKey) -> Graph:
    # TODO: Validate the signature and active edge before changing adjacency.
    # TODO: Return an independent graph with both directions removed and station codes preserved.
    raise NotImplementedError
