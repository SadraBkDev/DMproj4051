from collections.abc import Mapping, MutableSet, Set
from dataclasses import dataclass

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

from ..crypto.chain import Passport
from ..crypto.keys import PublicDirectory
from ..crypto.message import open_message
from ..metro.compare import Comparison
from ..metro.routing import Adjacency


VALID_SHORTEST = "VALID-SHORTEST"
VALID_ALTERNATIVE = "VALID-ALTERNATIVE"
REJECTED = "REJECTED"


@dataclass(frozen=True)
class Finding:
    code: str
    position: int | None = None

    def __str__(self) -> str:
        # TODO: Render the code with its one-based record position when available.
        raise NotImplementedError


@dataclass(frozen=True)
class Report:
    status: str
    path: tuple[int, ...] = ()
    errors: tuple[Finding, ...] = ()
    comparison: Comparison | None = None
    message: str | None = None

    @property
    def first_bad_record(self) -> int | None:
        # TODO: Return the earliest positioned finding, or None.
        raise NotImplementedError


def inspect_stamps(packet: Passport, sender_key: Ed25519PublicKey,
                   station_keys: Mapping[int, Ed25519PublicKey], g: Adjacency,
                   tolerance: int, *, complete: bool) -> tuple[list[Finding], list[int]]:
    # TODO: Validate packet fields and report bad_sender_sig when h_0 fails authentication.
    # TODO: Check each signature against its own record hash, independently of broken_link.
    # TODO: Recompute the preceding hash for each link and keep scanning after a finding.
    # TODO: Check index, prev, current station and the preceding record's next field.
    # TODO: Check origin, END and destination. Require a final stamp only in complete mode.
    # TODO: Check every adjacency and signed timestamp against the edge weight and tolerance.
    # TODO: Report findings at the observed list position, even when i was altered or a stamp removed.
    raise NotImplementedError


def verify(packet: Passport, sender_key: Ed25519PublicKey,
           station_keys: Mapping[int, Ed25519PublicKey], g: Adjacency,
           seen_ids: Set[bytes], tolerance: int = 1) -> tuple[list[Finding], list[int]]:
    # TODO: Report a repeated accepted msg_id and inspect the complete passport.
    # TODO: Leave replay state updates to receive after all checks pass.
    raise NotImplementedError


def receive(packet: Passport | bytes, private_key: X25519PrivateKey, directory: PublicDirectory,
            g: Adjacency, seen_ids: MutableSet[bytes], *, tolerance: int = 1, k: int = 10) -> Report:
    # TODO: Decode bytes and reject malformed packets with a structured report.
    # TODO: Verify replay, signatures, links, route and signed times before opening the message.
    # TODO: Derive Mohsen's key, authenticate/decode and distinguish bad_tag from invalid text.
    # TODO: Compute the route comparison and reserve msg_id only after successful verification.
    # TODO: Make the final replay check and insertion indivisible for a shared receiver cache.
    # TODO: Set the final status from the findings and delta. Release plaintext only on acceptance.
    raise NotImplementedError
