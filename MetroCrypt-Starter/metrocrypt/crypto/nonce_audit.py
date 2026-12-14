"""Optional audit of commitments in the small-integer Schnorr teaching model."""

from dataclasses import dataclass
from enum import Enum

@dataclass(frozen=True)
class ToyTranscript:
    """Public commitment r, explicit teaching challenge e, and response s."""

    r: int
    e: int
    s: int


class NonceAudit(str, Enum):
    DISTINCT_COMMITMENTS = "distinct_commitments"
    INDISTINGUISHABLE = "indistinguishable"
    REUSE_EVIDENCE = "reuse_evidence"


def verify_transcript(y: int, transcript: ToyTranscript) -> bool:
    """Check a public transcript in the fixed toy group (P, Q, G).

    Require strict integers, nonidentity subgroup elements for y and r,
    and 0 <= e, s < Q. Raise ValueError for malformed inputs. Return
    the result of the existing Schnorr verification equation for valid
    inputs. An explicit challenge models the guide's numeric example.
    """
    # TODO: Check the fixed group's public elements and scalar ranges.
    # TODO: Delegate equation checking to schnorr_toy.verify_equation.
    raise NotImplementedError


def compare_challenges(first: int, second: int) -> tuple[int, bool]:
    """Return the canonical residue of first - second and its invertibility.

    Both operands are strict integers in 0..Q-1. Raise ValueError for an
    invalid operand. In the fixed prime-order group only residue 0 is
    noninvertible. The result uses public challenges only.
    """
    # TODO: Reduce the challenge difference modulo Q and check invertibility.
    raise NotImplementedError


def audit_nonce_pair(y: int, first: ToyTranscript, second: ToyTranscript) -> NonceAudit:
    """Classify two valid transcripts under the same toy public key.

    Raise ValueError if either transcript is malformed or fails verification.
    Different commitments are distinct. An equal commitment with equal
    challenges is indistinguishable from a duplicate observation.
    An equal commitment with distinct challenges is evidence of nonce reuse.
    """
    # TODO: Verify both transcripts before drawing a conclusion.
    # TODO: Distinguish the three outcomes using public commitments and challenges.
    raise NotImplementedError
