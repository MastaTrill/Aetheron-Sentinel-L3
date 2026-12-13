"""Tests for UnumAttestationAdapter PQ payload binding.

These tests use deterministic sentinel and stub PQ keys. The real
Dilithium round-trip is skipped cleanly when dilithium-py is not
installed, and the whole module is skipped when the eth-account
stack is unavailable (for example in a pq-only CI install).
"""

from __future__ import annotations

import hashlib
import hmac
import importlib.util
import unittest

try:
    from eth_account import Account
    from eth_account.messages import encode_defunct
    from eth_hash.auto import keccak

    from aetheron_sentinel_l3.pq_backend import (
        MockDilithiumBackend,
        RealDilithiumBackend,
    )
    from aetheron_sentinel_l3.unum_attestation import UnumAttestationAdapter
except ImportError as exc:  # pragma: no cover - depends on install extras
    raise unittest.SkipTest(f"eth-account stack unavailable: {exc}") from exc

SENTINEL_PRIVATE_KEY = "0x" + "11" * 32
ACCOUNT = "0x" + "22" * 20
OTHER_ACCOUNT = "0x" + "23" * 20
MESSAGE_HASH = "0x" + "33" * 32
OTHER_MESSAGE_HASH = "0x" + "34" * 32
NONCE = 7


class StubPQBackend:
    """Deterministic HMAC stub with a stable public-key identity.

    This is a test double, not a PQ scheme: anyone who knows the
    stub secret can forge signatures, which is exactly why the
    adapter binding logic is what is under test here.
    """

    def __init__(self) -> None:
        self._public_key = b"stub-dilithium-public-key-for-tests"
        self._secret = b"stub-secret-for-tests-only"

    def public_key(self) -> bytes:
        return self._public_key

    def public_key_hash(self) -> bytes:
        return keccak(self._public_key)

    def sign(self, payload: str) -> str:
        return hmac.new(self._secret, payload.encode(), hashlib.sha256).hexdigest()

    def verify(self, payload: str, signature: str) -> bool:
        return isinstance(signature, str) and hmac.compare_digest(
            signature, self.sign(payload)
        )


class NoPublicKeyBackend(StubPQBackend):
    """Stub that cannot report its public key or hash."""

    def public_key(self) -> None:
        return None

    def public_key_hash(self) -> None:
        return None


class UnumAttestationAdapterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.backend = StubPQBackend()
        self.adapter = UnumAttestationAdapter(self.backend, SENTINEL_PRIVATE_KEY)
        self.pk_hash = "0x" + self.backend.public_key_hash().hex()
        payload = self.adapter.canonical_pq_payload(
            ACCOUNT, MESSAGE_HASH, NONCE, self.pk_hash
        )
        assert payload is not None
        self.payload = payload
        self.signature = self.backend.sign(payload)

    def attest(self, **overrides: object) -> bytes | None:
        kwargs: dict[str, object] = {
            "account": ACCOUNT,
            "message_hash": MESSAGE_HASH,
            "nonce": NONCE,
            "dilithium_pk_hash": self.pk_hash,
            "dilithium_signature": self.signature,
        }
        kwargs.update(overrides)
        return self.adapter.attest(**kwargs)  # type: ignore[arg-type]

    def test_canonical_payload_is_packed_encoding_hex(self) -> None:
        expected = (
            bytes(12)
            + bytes.fromhex(ACCOUNT[2:])
            + bytes.fromhex(MESSAGE_HASH[2:])
            + NONCE.to_bytes(32, "big")
            + bytes.fromhex(self.pk_hash[2:])
        )
        self.assertEqual(len(expected), 128)
        self.assertEqual(self.payload, "0x" + expected.hex())

    def test_valid_attestation_recovers_to_sentinel(self) -> None:
        signature = self.attest()
        self.assertIsNotNone(signature)
        assert signature is not None
        self.assertEqual(len(signature), 65)
        inner_hash = keccak(bytes.fromhex(self.payload[2:]))
        recovered = Account.recover_message(
            encode_defunct(inner_hash), signature=signature
        )
        self.assertEqual(recovered, self.adapter.address)
        hex_signature = self.adapter.attest_hex(
            ACCOUNT, MESSAGE_HASH, NONCE, self.pk_hash, self.signature
        )
        self.assertEqual(hex_signature, "0x" + signature.hex())

    def test_mutated_account_returns_none(self) -> None:
        self.assertIsNone(self.attest(account=OTHER_ACCOUNT))

    def test_mutated_message_hash_returns_none(self) -> None:
        self.assertIsNone(self.attest(message_hash=OTHER_MESSAGE_HASH))

    def test_mutated_nonce_returns_none(self) -> None:
        self.assertIsNone(self.attest(nonce=NONCE + 1))

    def test_mutated_pk_hash_returns_none(self) -> None:
        other_pk_hash = "0x" + "99" * 32
        self.assertIsNone(self.attest(dilithium_pk_hash=other_pk_hash))
        other_payload = self.adapter.canonical_pq_payload(
            ACCOUNT, MESSAGE_HASH, NONCE, other_pk_hash
        )
        assert other_payload is not None
        resigned = self.backend.sign(other_payload)
        self.assertIsNone(
            self.attest(
                dilithium_pk_hash=other_pk_hash,
                dilithium_signature=resigned,
            )
        )

    def test_invalid_signature_returns_none(self) -> None:
        self.assertIsNone(self.attest(dilithium_signature="00" * 32))
        self.assertIsNone(self.attest(dilithium_signature=""))
        free_payload_signature = self.backend.sign("arbitrary payload")
        self.assertIsNone(self.attest(dilithium_signature=free_payload_signature))

    def test_malformed_inputs_return_none(self) -> None:
        cases: list[dict[str, object]] = [
            {"account": "0x1234"},
            {"account": "0x" + "zz" * 20},
            {"account": "0x" + "22" * 21},
            {"account": bytes(20)},
            {"account": None},
            {"message_hash": "0x1234"},
            {"message_hash": "0x" + "zz" * 32},
            {"message_hash": "0x" + "33" * 31},
            {"dilithium_pk_hash": "0x123"},
            {"dilithium_pk_hash": "not-hex"},
            {"nonce": -1},
            {"nonce": 1 << 256},
            {"nonce": True},
            {"nonce": "7"},
            {"nonce": 7.5},
            {"nonce": None},
            {"dilithium_signature": None},
            {"dilithium_signature": b"bytes-not-str"},
            {"dilithium_signature": 12345},
        ]
        for case in cases:
            with self.subTest(case=case):
                self.assertIsNone(self.attest(**case))

    def test_mock_backend_refused_without_opt_in(self) -> None:
        with self.assertRaises(ValueError):
            UnumAttestationAdapter(MockDilithiumBackend(), SENTINEL_PRIVATE_KEY)

    def test_mock_backend_opt_in_round_trip(self) -> None:
        backend = MockDilithiumBackend()
        adapter = UnumAttestationAdapter(
            backend,
            SENTINEL_PRIVATE_KEY,
            allow_insecure_mock_backend=True,
        )
        pk_hash_bytes = backend.public_key_hash()
        self.assertIsNotNone(pk_hash_bytes)
        assert pk_hash_bytes is not None
        pk_hash = "0x" + pk_hash_bytes.hex()
        payload = adapter.canonical_pq_payload(ACCOUNT, MESSAGE_HASH, NONCE, pk_hash)
        assert payload is not None
        signature = adapter.attest(
            ACCOUNT, MESSAGE_HASH, NONCE, pk_hash, backend.sign(payload)
        )
        self.assertIsNotNone(signature)

    def test_backend_without_public_key_fails_closed(self) -> None:
        backend = NoPublicKeyBackend()
        adapter = UnumAttestationAdapter(backend, SENTINEL_PRIVATE_KEY)
        payload = adapter.canonical_pq_payload(
            ACCOUNT, MESSAGE_HASH, NONCE, self.pk_hash
        )
        assert payload is not None
        self.assertIsNone(
            adapter.attest(
                ACCOUNT,
                MESSAGE_HASH,
                NONCE,
                self.pk_hash,
                backend.sign(payload),
            )
        )

    @unittest.skipUnless(
        importlib.util.find_spec("dilithium_py") is not None,
        "dilithium-py is not installed",
    )
    def test_real_dilithium_backend_round_trip(self) -> None:
        backend = RealDilithiumBackend(seed=b"u" * 48)
        adapter = UnumAttestationAdapter(backend, SENTINEL_PRIVATE_KEY)
        pk_hash_bytes = backend.public_key_hash()
        self.assertIsNotNone(pk_hash_bytes)
        assert pk_hash_bytes is not None
        self.assertEqual(pk_hash_bytes, keccak(backend.public_key() or b""))
        pk_hash = "0x" + pk_hash_bytes.hex()
        payload = adapter.canonical_pq_payload(ACCOUNT, MESSAGE_HASH, NONCE, pk_hash)
        assert payload is not None
        signature = backend.sign(payload)
        attestation = adapter.attest(ACCOUNT, MESSAGE_HASH, NONCE, pk_hash, signature)
        self.assertIsNotNone(attestation)
        assert attestation is not None
        inner_hash = keccak(bytes.fromhex(payload[2:]))
        recovered = Account.recover_message(
            encode_defunct(inner_hash), signature=attestation
        )
        self.assertEqual(recovered, adapter.address)
        self.assertIsNone(
            adapter.attest(ACCOUNT, MESSAGE_HASH, NONCE + 1, pk_hash, signature)
        )


if __name__ == "__main__":
    unittest.main()
