from dataclasses import dataclass


HASH_BYTES = 32
SIGNATURE_BYTES = 64
HEADER_BYTES = 124
STAMP_BYTES = 112


@dataclass(frozen=True)
class Header:
    msg_id: bytes
    a: int
    b: int
    t_0: int
    nonce: bytes
    C: bytes
    tag: bytes
    sig_0: bytes


@dataclass(frozen=True)
class Record:
    i: int
    prev: int
    station: int
    next: int
    t_i: int
    h_prev: bytes
    sig_i: bytes


@dataclass(frozen=True)
class Passport:
    header: Header
    records: tuple[Record, ...] = ()


def header_hash(header: Header) -> bytes:
    # TODO: Hash msg_id, >HHQ(a, b, t_0) and SHA256(C), in that order.
    raise NotImplementedError


def record_hash(record: Record) -> bytes:
    # TODO: Hash h_prev followed by >HHHHQ32s(i, prev, station, next, t_i, h_prev).
    # TODO: Keep the signature outside the hashed record body.
    raise NotImplementedError


def serialize(packet: Passport) -> bytes:
    # TODO: Validate fixed byte fields and unsigned integer widths before encoding.
    # TODO: Pack >16sHHQ12sI, C, tag, sig_0, then each 48-byte stamp body and 64-byte signature.
    raise NotImplementedError


def deserialize(data: bytes) -> Passport:
    # TODO: Check the fixed header and declared ciphertext length against the actual byte count.
    # TODO: Decode only complete 112-byte records. Reject partial data with ValueError.
    # TODO: Produce an immutable Passport. Leave authenticity and route checks to the verifier.
    raise NotImplementedError


def serialize_json(packet: Passport) -> str:
    # TODO: Export the exact wire bytes as packet_hex with format "metrocrypt-passport-v1".
    raise NotImplementedError


def deserialize_json(data: str) -> Passport:
    # TODO: Validate the envelope and hex text, then pass the decoded bytes through deserialize.
    raise NotImplementedError
