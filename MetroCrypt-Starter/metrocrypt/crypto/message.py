from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey


MESSAGE_ID_BYTES = 16
NONCE_BYTES = 12
TAG_BYTES = 16
KEY_BYTES = 32


class MessageError(ValueError):
    """The encrypted message cannot be authenticated or decoded."""


class MessageTextError(MessageError):
    """The authenticated plaintext violates the message text format."""


def derive_key(my_private: X25519PrivateKey, peer_public: X25519PublicKey, msg_id: bytes) -> bytes:
    # TODO: Validate the 16-byte message ID, exchange with X25519 and use HKDF-SHA256.
    # TODO: Use msg_id as salt, b"MetroCrypt/v1" as info and a 32-byte output.
    raise NotImplementedError


def associated_data(msg_id: bytes, a: int, b: int) -> bytes:
    # TODO: Concatenate msg_id and the two station codes encoded as >HH.
    raise NotImplementedError


def seal(key: bytes, message: str, aad: bytes) -> tuple[bytes, bytes, bytes]:
    # TODO: Encode the text as UTF-8 and generate a fresh 12-byte nonce.
    # TODO: Encrypt with AES-256-GCM and return (nonce, ciphertext, separate 16-byte tag).
    raise NotImplementedError


def open_message(key: bytes, nonce: bytes, c: bytes, tag: bytes, aad: bytes) -> str:
    # TODO: Check field lengths and authenticate with the original nonce, ciphertext, tag and AAD.
    # TODO: Convert an authentication failure to MessageError, then decode authenticated UTF-8.
    # TODO: Raise MessageTextError if the authenticated bytes are not valid UTF-8.
    raise NotImplementedError
