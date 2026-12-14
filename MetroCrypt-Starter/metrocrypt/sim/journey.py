from collections.abc import Sequence

from ..crypto.chain import Passport
from ..crypto.keys import EndpointKeys, Keys, PublicEndpoint
from ..metro.routing import Adjacency


def create_passport(a: int, b: int, t_0: int, message: str, ali: EndpointKeys,
                    mohsen: PublicEndpoint) -> Passport:
    # TODO: Validate endpoint IDs and t_0, then allocate a new 16-byte message ID.
    # TODO: Derive the message key, build the AAD and seal the text.
    # TODO: Sign h_0 with Ali's signing key and return the header with an empty stamp tuple.
    raise NotImplementedError


def run_journey(g: Adjacency, keys: Keys, path: Sequence[int], message: str,
                *, start_time: int = 1000, timestamps: Sequence[int] | None = None,
                tolerance: int = 1) -> Passport:
    # TODO: Check the route and prepare one unsigned 64-bit time per station.
    # TODO: Advance the default clock by each edge weight. Permit explicit times for valid delays.
    # TODO: Initialize the header with t_0=max(0, first_timestamp-2).
    # TODO: Call forward for each station using only that station's private signing key.
    # TODO: Use END for the destination stamp and return the complete passport.
    raise NotImplementedError
