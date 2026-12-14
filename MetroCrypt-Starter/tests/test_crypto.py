from dataclasses import replace
from hashlib import sha256
import json
from struct import pack

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from metrocrypt.crypto.chain import (
    Header, Record, deserialize, deserialize_json, header_hash, record_hash, serialize, serialize_json,
)
from metrocrypt.crypto.keys import generate_keys, load_public_keys
from metrocrypt.crypto.message import MessageError, MessageTextError, associated_data, derive_key, open_message, seal
from metrocrypt.crypto.schnorr_toy import ToySigner, diffie_hellman, verify, verify_equation
from metrocrypt.crypto.signing import check, sign


def test_directory_contains_only_key_material_for_public_roles(tmp_path):
    path = tmp_path / "public_keys.json"
    keys = generate_keys([1, 2], path)
    exported = json.loads(path.read_text(encoding="utf-8"))
    assert set(exported) == {"ali", "mohsen", "stations", "control"}
    for role in ("ali", "mohsen"):
        endpoint = getattr(keys, role)
        assert exported[role] == {
            "x25519": endpoint.exchange.public_key().public_bytes_raw().hex(),
            "ed25519": endpoint.signing.public_key().public_bytes_raw().hex(),
        }
    assert exported["stations"] == {str(code): key.public_key().public_bytes_raw().hex()
                                     for code, key in keys.stations.items()}
    assert exported["control"] == keys.control.public_key().public_bytes_raw().hex()
    loaded = load_public_keys(path)
    assert loaded.ali.signing.public_bytes_raw() == keys.public.ali.signing.public_bytes_raw()
    assert loaded.mohsen.exchange.public_bytes_raw() == keys.public.mohsen.exchange.public_bytes_raw()
    assert len({*exported["stations"].values(), exported["control"]}) == 3


@pytest.mark.parametrize("invalid", ["invalid-hex", "10", "", "ab" * 33])
def test_malformed_directory_key_is_rejected(tmp_path, invalid):
    path = tmp_path / "public_keys.json"
    generate_keys([1], path)
    data = json.loads(path.read_text(encoding="utf-8"))
    data["stations"]["1"] = invalid
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        load_public_keys(path)


def test_x25519_hkdf_agreement_and_message_separation():
    alice = X25519PrivateKey.from_private_bytes(bytes([7]) * 32)
    mohsen = X25519PrivateKey.from_private_bytes(bytes([9]) * 32)
    first_id = bytes(range(16))
    first = derive_key(alice, mohsen.public_key(), first_id)
    assert first == derive_key(mohsen, alice.public_key(), first_id)
    assert len(first) == 32
    assert first != derive_key(alice, mohsen.public_key(), bytes(16))
    with pytest.raises(ValueError):
        derive_key(alice, mohsen.public_key(), bytes(15))


def flip_first_byte(value):
    return bytes([value[0] ^ 1]) + value[1:]


@pytest.mark.parametrize("field", ["key", "nonce", "ciphertext", "tag", "aad"])
def test_gcm_authenticates_all_inputs(field):
    msg_id = bytes(range(16))
    key = bytes(32)
    aad = associated_data(msg_id, 0x0102, 0x0304)
    assert aad == msg_id + bytes.fromhex("01020304")
    nonce, ciphertext, tag = seal(key, "Salam Mohsen", aad)
    assert (len(nonce), len(ciphertext), len(tag)) == (12, 12, 16)
    assert AESGCM(key).decrypt(nonce, ciphertext + tag, aad) == b"Salam Mohsen"
    assert open_message(key, nonce, ciphertext, tag, aad) == "Salam Mohsen"
    inputs = dict(key=key, nonce=nonce, ciphertext=ciphertext, tag=tag, aad=aad)
    inputs[field] = flip_first_byte(inputs[field])
    with pytest.raises(MessageError):
        open_message(*inputs.values())


def test_authentication_precedes_utf8_decode():
    key, nonce, aad = bytes(32), bytes(12), bytes(20)
    combined = AESGCM(key).encrypt(nonce, b"\xff", aad)
    with pytest.raises(MessageTextError):
        open_message(key, nonce, combined[:-16], combined[-16:], aad)
    with pytest.raises(MessageError) as failure:
        open_message(key, nonce, combined[:-16], flip_first_byte(combined[-16:]), aad)
    assert not isinstance(failure.value, MessageTextError)


def test_signed_hashes_follow_the_document_byte_order():
    identifier = bytes(range(16))
    header = Header(identifier, 0x0102, 0x0304, 0x0102030405060708, bytes(12), b"hi", bytes(16), bytes(64))
    expected = sha256(identifier + bytes.fromhex("010203040102030405060708") + sha256(b"hi").digest()).digest()
    assert header_hash(header) == expected
    assert header_hash(replace(header, C=b"Hi")) != expected
    assert header_hash(replace(header, tag=b"X" * 16)) == expected
    record = Record(1, 0, 0x0102, 0x0304, 0x0102030405060709, expected, bytes(64))
    body = bytes.fromhex("00010000010203040102030405060709") + expected
    assert record_hash(record) == sha256(expected + body).digest()
    assert record_hash(replace(record, sig_i=b"X" * 64)) == record_hash(record)
    assert record_hash(replace(record, next=9)) != record_hash(record)


def test_ed25519_validates_key_signature_and_digest():
    key = Ed25519PrivateKey.generate()
    outsider = Ed25519PrivateKey.generate()
    digest = sha256(b"metro stamp").digest()
    signature = sign(key, digest)
    assert len(signature) == 64
    key.public_key().verify(signature, digest)
    assert check(key.public_key(), signature, digest)
    assert not check(outsider.public_key(), signature, digest)
    assert not check(None, signature, digest)
    assert not check(key.public_key(), signature[:-1], digest)
    assert not check(key.public_key(), signature, flip_first_byte(digest))


def test_wire_offsets_record_order_and_json_roundtrip(journey):
    _, _, passport = journey
    wire = serialize(passport)
    h = passport.header
    offset = 124 + len(h.C)
    expected = pack(">16sHHQ12sI", h.msg_id, 1, 4, 998, h.nonce, len(h.C))
    assert wire[:44] == expected
    assert wire[44:44 + len(h.C)] == h.C
    assert wire[44 + len(h.C):60 + len(h.C)] == h.tag
    assert wire[60 + len(h.C):offset] == h.sig_0
    assert len(wire) == offset + 3 * 112
    headers = [(1, 0, 1, 2, 1000), (2, 1, 2, 4, 1003), (3, 2, 4, 65535, 1007)]
    previous_hash = header_hash(h)
    for index, (record, fields) in enumerate(zip(passport.records, headers, strict=True)):
        start = offset + 112 * index
        assert wire[start:start + 48] == pack(">HHHHQ32s", *fields, previous_hash)
        assert wire[start + 48:start + 112] == record.sig_i
        previous_hash = record_hash(record)
    assert deserialize(wire) == passport
    envelope = serialize_json(passport)
    assert json.loads(envelope) == {"format": "metrocrypt-passport-v1", "packet_hex": wire.hex()}
    assert deserialize_json(envelope) == passport


@pytest.mark.parametrize("variant", ["short-header", "short-record", "trailing-byte", "false-length"])
def test_deserialize_rejects_malformed_framing(journey, variant):
    wire = serialize(journey[2])
    malformed = {
        "short-header": wire[:123],
        "short-record": wire[:-1],
        "trailing-byte": wire + b"\x00",
        "false-length": wire[:40] + b"\xff" * 4 + wire[44:],
    }
    with pytest.raises(ValueError):
        deserialize(malformed[variant])


@pytest.mark.parametrize("field,value", [
    ("msg_id", b"x" * 15), ("nonce", b"x" * 13), ("tag", b"x" * 15),
    ("sig_0", b"x" * 63), ("a", 65536), ("t_0", -1),
])
def test_serialize_rejects_unrepresentable_fields(journey, field, value):
    packet = journey[2]
    with pytest.raises(ValueError):
        serialize(replace(packet, header=replace(packet.header, **{field: value})))


def test_teaching_examples_match_the_proposal():
    assert diffie_hellman(23, 5, 6, 15) == (8, 19, 2)
    assert verify_equation(23, 11, 2, 8, 9, 4, 6)
    assert not verify_equation(23, 11, 2, 8, 9, 4, 7)


def test_19_toy_signer_uses_each_commitment_at_most_once():
    signer = ToySigner(3)
    messages = [f"teaching sample {i}".encode() for i in range(10)]
    signatures = [signer.sign(message) for message in messages]
    assert signer.public == 8
    assert len({r for r, _ in signatures}) == 10
    assert all(verify(signer.public, message, signature)
               for message, signature in zip(messages, signatures, strict=True))
    with pytest.raises(ValueError):
        signer.sign(b"nonce pool exhausted")
