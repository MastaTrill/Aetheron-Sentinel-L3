"""Unum dual-key attestation adapter (sentinel ECDSA + Dilithium PQ).

The PQ signature is verified against a payload derived inside this
module from the attested fields. Callers cannot supply a free-form
payload: a signature over anything other than the canonical payload
for the exact account, message hash, nonce and Dilithium public-key
hash being attested will not verify here.

What the Dilithium signer must sign
-----------------------------------
Sign the exact ASCII string returned by
``UnumAttestationAdapter.canonical_pq_payload(account, message_hash,
nonce, dilithium_pk_hash)``. That string is ``"0x"`` followed by the
lowercase hex encoding of the 128-byte canonical packed encoding:

    padded_account (32 bytes: 12 zero bytes || 20-byte account)
    || message_hash (32 bytes)
    || nonce (32 bytes, big-endian uint256)
    || dilithium_pk_hash (32 bytes)

``dilithium_pk_hash`` must equal Keccak-256 of the packed Dilithium
public key exposed by the configured PQ backend
(``backend.public_key()`` / ``backend.public_key_hash()``).
Attestation fails closed (returns None) if the backend cannot
report its public key or hash, or if the supplied hash differs.

The sentinel ECDSA signature format is unchanged: EIP-191 over
``keccak256(padded_account || message_hash || nonce32 ||
dilithium_pk_hash)``, i.e. the inner hash is keccak256 of the same
128-byte packed encoding the PQ signer signs. Binding the digest
to a chain id or moving to EIP-712 is a deliberate follow-up and
is not part of this change.

Mock backend hazard: MockDilithiumBackend signatures are forgeable
by anyone, so the adapter refuses it unless the caller explicitly
passes ``allow_insecure_mock_backend=True`` for tests or local
development. Never enable that flag in production.
"""

from __future__ import annotations

import hmac
import re
from typing import Protocol

from eth_account import Account
from eth_hash.auto import keccak

from .pq_backend import MockDilithiumBackend

_ACCOUNT_RE = re.compile(r"(?:0[xX])?[0-9a-fA-F]{40}")
_HASH_RE = re.compile(r"(?:0[xX])?[0-9a-fA-F]{64}")
_UINT256_MAX = (1 << 256) - 1


def _parse_hex(value: object, pattern: re.Pattern[str], length: int) -> bytes | None:
    """Parse a strict hex string of exactly ``length`` bytes, else None."""
    if not isinstance(value, str) or pattern.fullmatch(value) is None:
        return None
    raw = value[2:] if value[:2].lower() == "0x" else value
    parsed = bytes.fromhex(raw)
    return parsed if len(parsed) == length else None


def _canonical_packed(
    account: object,
    message_hash: object,
    nonce: object,
    dilithium_pk_hash: object,
) -> bytes | None:
    """Return the 128-byte canonical encoding, or None if malformed."""
    account_bytes = _parse_hex(account, _ACCOUNT_RE, 20)
    message_hash_bytes = _parse_hex(message_hash, _HASH_RE, 32)
    pk_hash_bytes = _parse_hex(dilithium_pk_hash, _HASH_RE, 32)
    if account_bytes is None or message_hash_bytes is None or pk_hash_bytes is None:
        return None
    if isinstance(nonce, bool) or not isinstance(nonce, int):
        return None
    if nonce < 0 or nonce > _UINT256_MAX:
        return None
    return (
        bytes(12)
        + account_bytes
        + message_hash_bytes
        + nonce.to_bytes(32, "big")
        + pk_hash_bytes
    )


class PQVerifier(Protocol):
    """PQ backend surface the adapter depends on.

    ``public_key`` and ``public_key_hash`` let the adapter check
    that the attested ``dilithium_pk_hash`` really is Keccak-256 of
    the backend public key, instead of trusting a caller-supplied
    hash. Backends that cannot report either must return None, in
    which case attestation fails closed.
    """

    def verify(self, payload: str, signature: str) -> bool: ...

    def public_key(self) -> bytes | None: ...

    def public_key_hash(self) -> bytes | None: ...


class UnumAttestationAdapter:
    """Produce sentinel ECDSA attestations gated by a PQ signature.

    The PQ signature must be over ``canonical_pq_payload(...)`` for
    the exact fields being attested (see module docstring), and
    ``dilithium_pk_hash`` must match the configured backend key.
    Every validation failure returns None; nothing is signed on a
    failed or malformed request.
    """

    def __init__(
        self,
        pq_backend: PQVerifier,
        sentinel_private_key: bytes | str,
        *,
        allow_insecure_mock_backend: bool = False,
    ) -> None:
        if isinstance(pq_backend, MockDilithiumBackend) and not (
            allow_insecure_mock_backend
        ):
            raise ValueError(
                "MockDilithiumBackend signatures are forgeable; pass "
                "allow_insecure_mock_backend=True only for tests or "
                "local development, never in production"
            )
        self.pq = pq_backend
        self._account = Account.from_key(sentinel_private_key)

    @property
    def address(self) -> str:
        """Return the sentinel ECDSA address signatures recover to."""
        return self._account.address

    @staticmethod
    def canonical_pq_payload(
        account: str,
        message_hash: str,
        nonce: int,
        dilithium_pk_hash: str,
    ) -> str | None:
        """Return the exact string the Dilithium signer must sign.

        This is ``"0x"`` plus lowercase hex of the 128-byte packed
        encoding described in the module docstring, or None if any
        field is malformed.
        """
        packed = _canonical_packed(account, message_hash, nonce, dilithium_pk_hash)
        return None if packed is None else "0x" + packed.hex()

    def _expected_pk_hash(self) -> bytes | None:
        """Return Keccak-256 of the backend public key, or None.

        Prefers hashing ``public_key()`` here so a backend cannot
        report a hash that does not match its own key. Falls back
        to ``public_key_hash()`` only when no key is exposed, and
        cross-checks the two when both are available.
        """
        try:
            public_key = self.pq.public_key()
            reported_hash = self.pq.public_key_hash()
        except Exception:  # noqa: BLE001 - fail closed
            return None
        if isinstance(public_key, (bytes, bytearray)) and public_key:
            expected = keccak(bytes(public_key))
            if reported_hash is not None and (
                not isinstance(reported_hash, (bytes, bytearray))
                or not hmac.compare_digest(bytes(reported_hash), expected)
            ):
                return None
            return expected
        if isinstance(reported_hash, (bytes, bytearray)) and len(reported_hash) == 32:
            return bytes(reported_hash)
        return None

    def attest(
        self,
        account: str,
        message_hash: str,
        nonce: int,
        dilithium_pk_hash: str,
        dilithium_signature: str,
    ) -> bytes | None:
        """Return sentinel ECDSA signature bytes, or None.

        ``dilithium_signature`` must be a PQ signature over
        ``canonical_pq_payload(account, message_hash, nonce,
        dilithium_pk_hash)`` by the configured backend key, and
        ``dilithium_pk_hash`` must be Keccak-256 of that key.
        There is deliberately no caller-supplied payload parameter:
        the verified payload is derived here from the attested
        fields, so a signature minted for one tuple cannot be
        replayed for a mutated account, message hash, nonce or
        public-key hash. Malformed input returns None.
        """
        packed = _canonical_packed(account, message_hash, nonce, dilithium_pk_hash)
        if packed is None:
            return None
        if not isinstance(dilithium_signature, str) or not dilithium_signature:
            return None
        pk_hash_bytes = packed[96:128]
        expected_pk_hash = self._expected_pk_hash()
        if expected_pk_hash is None or not hmac.compare_digest(
            expected_pk_hash, pk_hash_bytes
        ):
            return None
        payload = "0x" + packed.hex()
        try:
            verified = self.pq.verify(payload, dilithium_signature)
        except Exception:  # noqa: BLE001 - fail closed
            return None
        if verified is not True:
            return None
        inner_hash = keccak(packed)
        prefix = b"\x19Ethereum Signed Message:\n32"
        digest = keccak(prefix + inner_hash)
        try:
            signed = self._account.unsafe_sign_hash(digest)
        except Exception:  # noqa: BLE001 - fail closed
            return None
        return bytes(signed.signature)

    def attest_hex(self, *args: object, **kwargs: object) -> str | None:
        """Return ``attest(...)`` as 0x-prefixed hex, or None."""
        signature = self.attest(*args, **kwargs)  # type: ignore[arg-type]
        return None if signature is None else "0x" + signature.hex()
