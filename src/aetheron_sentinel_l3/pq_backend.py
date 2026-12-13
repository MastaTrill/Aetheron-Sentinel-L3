from __future__ import annotations

import hashlib
import importlib.util
from dataclasses import dataclass
from typing import Protocol


def _keccak256(data: bytes) -> bytes | None:
    """Return the Keccak-256 digest of data, or None if unavailable.

    Tries pycryptodome first (declared in the pq extra), then eth_hash.
    Returning None lets callers fail closed instead of guessing a hash.
    """
    try:
        from Crypto.Hash import keccak as crypto_keccak

        return crypto_keccak.new(digest_bits=256, data=data).digest()
    except Exception:  # noqa: BLE001, S110 - try next backend
        pass
    try:
        from eth_hash.auto import keccak as eth_keccak

        return eth_keccak(data)
    except Exception:  # noqa: BLE001 - fail closed
        return None


class PQBackend(Protocol):
    def sign(self, payload: str) -> str: ...
    def verify(self, payload: str, signature: str) -> bool: ...
    def public_key(self) -> bytes | None: ...
    def public_key_hash(self) -> bytes | None: ...


@dataclass
class MockDilithiumBackend:
    domain: str = "dilithium-mock-v1"

    def sign(self, payload: str) -> str:
        return (
            "pqext:"
            + hashlib.sha512(f"{self.domain}:{payload}".encode()).hexdigest()
        )

    def verify(self, payload: str, signature: str) -> bool:
        return signature == self.sign(payload)



    def public_key(self) -> bytes | None:
        """Return deterministic mock public key bytes.

        This is not a real Dilithium key. It exists only so the mock
        backend has a stable identity whose hash can be checked; the
        mock signature scheme itself remains forgeable by anyone.
        """
        return f"mock-dilithium-public-key:{self.domain}".encode()

    def public_key_hash(self) -> bytes | None:
        """Return Keccak-256 of the mock public key, or None."""
        return _keccak256(self.public_key() or b"")

class RealDilithiumBackend:
    def __init__(self, seed: bytes | None = None) -> None:
        if importlib.util.find_spec("dilithium_py") is None:
            raise ModuleNotFoundError(
                "RealDilithiumBackend requires optional dependency 'dilithium_py'."
            )
        from dilithium_py import dilithium

        self._dilithium = dilithium
        if seed is not None:
            try:
                self._dilithium.Dilithium2.set_drbg_seed(seed)
            except Warning:
                pass
        first, second = self._dilithium.Dilithium2.keygen()
        if isinstance(first, (bytes, bytearray)) and isinstance(second, (bytes, bytearray)):
            self.pk = bytes(first)
            self.sk = bytes(second)
            self.pk_packed = self.pk
            self.sk_packed = self.sk
        else:
            self.sk = first
            self.pk = second
            self.sk_packed = self._dilithium.Dilithium2._pack_sk(*self.sk)
            self.pk_packed = self._dilithium.Dilithium2._pack_pk(*self.pk)

    def sign(self, payload: str) -> str:
        signature = self._dilithium.Dilithium2.sign(
            self.sk_packed, payload.encode("utf-8")
        )
        return signature.hex()

    def verify(self, payload: str, signature: str) -> bool:
        try:
            sig_bytes = bytes.fromhex(signature)
            return bool(
                self._dilithium.Dilithium2.verify(
                    self.pk_packed, payload.encode("utf-8"), sig_bytes
                )
            )
        except Exception:  # noqa: BLE001 - fail closed
            return False

    def public_key(self) -> bytes | None:
        """Return the packed Dilithium public key bytes."""
        return bytes(self.pk_packed) if self.pk_packed else None

    def public_key_hash(self) -> bytes | None:
        """Return Keccak-256 of the packed public key, or None."""
        pk = self.public_key()
        return _keccak256(pk) if pk else None
