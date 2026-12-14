from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from ..crypto.chain import Passport
from ..crypto.keys import PublicDirectory
from ..metro.routing import Adjacency


def stamp(packet: Passport, me: int, private_key: Ed25519PrivateKey, next_code: int, t: int) -> Passport:
    # TODO: Check the expected station, destination sentinel, stamp index and timestamp bounds.
    # TODO: Use the header hash for the first stamp and the previous record hash thereafter.
    # TODO: Fill i, prev, station, next, time and previous hash, then sign the new record.
    # TODO: Append the record to a new passport and preserve the original header and prefix.
    raise NotImplementedError


def forward(packet: Passport, me: int, private_key: Ed25519PrivateKey, next_code: int, t: int,
            g: Adjacency, directory: PublicDirectory, tolerance: int = 1) -> Passport:
    # TODO: Check the signatures and links on the incoming prefix with inspect_stamps.
    # TODO: Require the expected station, graph adjacency for incoming/outgoing hops and valid timing.
    # TODO: Refuse malformed prefixes and stamp only after the checks pass.
    raise NotImplementedError
