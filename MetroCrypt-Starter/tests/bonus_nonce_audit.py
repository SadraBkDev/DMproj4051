"""Optional acceptance tests for the public-transcript Schnorr audit."""

import pytest

from metrocrypt.crypto.nonce_audit import (
    NonceAudit,
    ToyTranscript,
    audit_nonce_pair,
    compare_challenges,
    verify_transcript,
)


@pytest.fixture
def repeated_commitment():
    return ToyTranscript(9, 4, 6), ToyTranscript(9, 7, 4)


@pytest.mark.parametrize("first,second,expected", [
    (7, 4, (3, True)),
    (4, 7, (8, True)),
    (0, 10, (1, True)),
    (4, 4, (0, False)),
])
def test_challenge_difference(first, second, expected):
    assert compare_challenges(first, second) == expected


def test_rejects_noncanonical_challenges():
    for bad in (-1, 11, True, 4.0, "4"):
        with pytest.raises(ValueError):
            compare_challenges(bad, 4)
        with pytest.raises(ValueError):
            compare_challenges(4, bad)


@pytest.mark.parametrize("y,transcript,expected", [
    (8, ToyTranscript(9, 4, 6), True),
    (8, ToyTranscript(9, 4, 7), False),
    (16, ToyTranscript(9, 4, 6), False),
    (8, ToyTranscript(9, 2, 0), True),
])
def test_public_verification_equation(y, transcript, expected):
    assert verify_transcript(y, transcript) is expected


def test_rejects_invalid_public_elements():
    for bad in (0, 1, 5, 23, True, 8.0):
        with pytest.raises(ValueError):
            verify_transcript(bad, ToyTranscript(9, 4, 6))
        with pytest.raises(ValueError):
            verify_transcript(8, ToyTranscript(bad, 4, 6))


def test_rejects_invalid_scalars_and_malformed_transcript():
    for bad in (-1, 11, True, 4.0):
        with pytest.raises(ValueError):
            verify_transcript(8, ToyTranscript(9, bad, 6))
        with pytest.raises(ValueError):
            verify_transcript(8, ToyTranscript(9, 4, bad))
    with pytest.raises(ValueError):
        verify_transcript(8, (9, 4))


def test_repeated_commitment_with_distinct_challenges(repeated_commitment):
    first, second = repeated_commitment
    assert audit_nonce_pair(8, first, second) is NonceAudit.REUSE_EVIDENCE
    assert audit_nonce_pair(8, second, first) is NonceAudit.REUSE_EVIDENCE


def test_a_second_public_key_and_commitment():
    assert audit_nonce_pair(16, ToyTranscript(13, 0, 7), ToyTranscript(13, 3, 8)) is (
        NonceAudit.REUSE_EVIDENCE
    )


def test_identical_transcripts_are_indistinguishable(repeated_commitment):
    first, _ = repeated_commitment
    copy = ToyTranscript(first.r, first.e, first.s)
    assert audit_nonce_pair(8, first, copy) is NonceAudit.INDISTINGUISHABLE


def test_equal_challenges_with_distinct_commitments(repeated_commitment):
    _, second = repeated_commitment
    assert audit_nonce_pair(8, second, ToyTranscript(4, 7, 1)) is NonceAudit.DISTINCT_COMMITMENTS


def test_invalid_transcript_cannot_be_evidence(repeated_commitment):
    first, _ = repeated_commitment
    bad = ToyTranscript(9, 7, 5)
    with pytest.raises(ValueError):
        audit_nonce_pair(8, first, bad)
    with pytest.raises(ValueError):
        audit_nonce_pair(8, bad, first)


def test_transcripts_under_incorrect_public_key(repeated_commitment):
    first, second = repeated_commitment
    with pytest.raises(ValueError):
        audit_nonce_pair(16, first, second)
