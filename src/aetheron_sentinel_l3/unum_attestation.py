"""
UnumAttestationAdapter for Aetheron Sentinel L3
------------------------------------------------
Verifies a Dilithium signature via RealDilithiumBackend (or any PQVerifier),
then emits the exact 65-byte classical attestation DualKeyUnum expects.
"""

from __future__ import annotations

from typing import Protocol

from eth_account import Account
from eth_hash.auto import keccak


class PQVerifier(Protocol):
    def verify(self, payload: str, signature: str) -> bool: ...


class UnumAttestationAdapter:
    def __init__(self, pq_backend: PQVerifier, sentinel_private_key: bytes | str) -> None:
        """
        pq_backend: RealDilithiumBackend or compatible verifier
        sentinel_private_key: 32-byte key (or 0x-hex) that controls the Sentinel address on DualKeyUnum
        """
        self.pq = pq_backend
        if isinstance(sentinel_private_key, str):
            sentinel_private_key = bytes.fromhex(sentinel_private_key.removeprefix("0x"))
        self._account = Account.from_key(sentinel_private_key)

    def attest(
        self,
        account: str,
        message_hash: str,
        nonce: int,
        dilithium_pk_hash: str,
        dilithium_signature: str,
        payload: str,
    ) -> bytes | None:
        """
        Returns 65-byte authData (r || s || v) if Dilithium verification succeeds, else None.
        The digest construction matches DualKeyUnum._verifySentinelAttestation.
        """
        if not self.pq.verify(payload, dilithium_signature):
            return None

        # Exact inner hash: keccak256(abi.encode(account, messageHash, nonce, dilithiumPkHash))
        # Using minimal ABI-compatible packing for the four fields.
        # Production deployments should switch to eth_abi.encode if the contract encoding changes.
        account_bytes = bytes.fromhex(account.removeprefix("0x")).rjust(32, b"\x00")
        msg_bytes = bytes.fromhex(message_hash.removeprefix("0x"))
        nonce_bytes = nonce.to_bytes(32, "big")
        pk_bytes = bytes.fromhex(dilithium_pk_hash.removeprefix("0x"))

        inner = keccak(account_bytes + msg_bytes + nonce_bytes + pk_bytes)

        # Ethereum signed message prefix (matches the contract)
        digest = keccak(b"\x19Ethereum Signed Message:\n32" + inner)

        signed = self._account.signHash(digest)
        return signed.signature  # 65 bytes

    def attest_hex(self, *args, **kwargs) -> str | None:
        result = self.attest(*args, **kwargs)
        return "0x" + result.hex() if result else None
