from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


def sign(private_key: Ed25519PrivateKey, digest: bytes) -> bytes:
    # TODO: Sign the supplied digest using the library's Ed25519 implementation.
    raise NotImplementedError


def check(public_key: Ed25519PublicKey | None, signature: bytes, digest: bytes) -> bool:
    # TODO: Return False for a missing key or invalid signature, and True after verification.
    raise NotImplementedError
