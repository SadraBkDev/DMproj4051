"""Local corrupted-packet fixtures for exercising defensive checks."""

from ..crypto.chain import Passport


def changed_timestamp(packet: Passport, index: int) -> Passport:
    # TODO: Change a copy of one stamp's time by one second for scenario 07.
    raise NotImplementedError


def changed_next(packet: Passport, index: int, next_code: int) -> Passport:
    # TODO: Replace the selected next code in a sample for scenario 08.
    raise NotImplementedError


def remove_stamp(packet: Passport, index: int) -> Passport:
    # TODO: Remove one stamp from a copy for scenarios 09 and 10.
    raise NotImplementedError


def swap_stamps(packet: Passport, first: int, second: int) -> Passport:
    # TODO: Return a copy with two stamps exchanged for scenario 11.
    raise NotImplementedError


def invalid_stamp_signature(packet: Passport, index: int) -> Passport:
    # TODO: Prepare a stamp with an invalid signature for scenario 12.
    raise NotImplementedError


def damaged_ciphertext(packet: Passport) -> Passport:
    # TODO: Flip one ciphertext bit in a sample for scenario 13.
    raise NotImplementedError


def damaged_tag(packet: Passport) -> Passport:
    # TODO: Flip one tag bit in a sample for scenario 14.
    raise NotImplementedError
