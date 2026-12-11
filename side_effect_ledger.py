#!/usr/bin/env python3
"""
Minimal Side-Effect Ledger for FathiMind public Core Pro.

Implements the RFC-0003 state machine and UNKNOWN recovery semantics
without external dependencies. In-memory store; suitable for embedding
or as a reference implementation. CONFIRMED requires independent
evidence. UNKNOWN is not auto-retryable.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
from typing import Any, Dict, List, Optional
import json
import uuid

VALID_STATES = frozenset({
    "PROPOSED", "APPROVAL_PENDING", "APPROVED", "EXECUTING",
    "CONFIRMED", "UNKNOWN", "REJECTED", "FAILED",
})

TERMINAL = frozenset({"CONFIRMED", "REJECTED", "FAILED"})


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def payload_hash(payload: Any) -> str:
    """Canonical SHA-256 of a JSON-serializable payload."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return sha256(canonical.encode("utf-8")).hexdigest()


@dataclass
class SideEffectEntry:
    effect_id: str
    idempotency_key: str
    action_type: str
    target: str
    payload_hash: str
    state: str = "PROPOSED"
    created_at: str = field(default_factory=_now)
    updated_at: str = field(default_factory=_now)
    evidence_snapshot_hash: Optional[str] = None
    policy_version: Optional[str] = None
    requester: Optional[str] = None
    approver: Optional[str] = None
    authorization_scope: Optional[str] = None
    issued_at: Optional[str] = None
    expires_at: Optional[str] = None
    provider_acknowledgement: Optional[Dict[str, Any]] = None
    verifier_id: Optional[str] = None
    audit_events: List[Dict[str, str]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.state not in VALID_STATES:
            raise ValueError(f"invalid state: {self.state}")
        self._audit("prepare")

    def _audit(self, event: str) -> None:
        self.audit_events.append({"event": event, "timestamp": _now()})
        self.updated_at = _now()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "effect_id": self.effect_id,
            "idempotency_key": self.idempotency_key,
            "state": self.state,
            "action_type": self.action_type,
            "target": self.target,
            "payload_hash": self.payload_hash,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "evidence_snapshot_hash": self.evidence_snapshot_hash,
            "policy_version": self.policy_version,
            "requester": self.requester,
            "approver": self.approver,
            "authorization_scope": self.authorization_scope,
            "issued_at": self.issued_at,
            "expires_at": self.expires_at,
            "provider_acknowledgement": self.provider_acknowledgement,
            "verifier_id": self.verifier_id,
            "audit_events": list(self.audit_events),
        }


class SideEffectLedger:
    """In-memory ledger enforcing RFC-0003 transitions and idempotency."""

    def __init__(self) -> None:
        self._by_effect: Dict[str, SideEffectEntry] = {}
        self._by_idem: Dict[str, str] = {}

    def propose(
        self,
        action_type: str,
        target: str,
        payload: Any,
        *,
        requester: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> SideEffectEntry:
        if not action_type or not target:
            raise ValueError("action_type and target required")
        ph = payload_hash(payload)
        ik = idempotency_key or str(uuid.uuid4())
        if ik in self._by_idem:
            existing = self._by_effect[self._by_idem[ik]]
            if existing.payload_hash != ph or existing.target != target:
                raise ValueError("idempotency key collision with different payload/target")
            return existing
        eid = str(uuid.uuid4())
        entry = SideEffectEntry(
            effect_id=eid,
            idempotency_key=ik,
            action_type=action_type,
            target=target,
            payload_hash=ph,
            requester=requester,
        )
        self._by_effect[eid] = entry
        self._by_idem[ik] = eid
        return entry

    def request_approval(self, effect_id: str) -> SideEffectEntry:
        e = self._get(effect_id)
        if e.state != "PROPOSED":
            raise ValueError(f"cannot request approval from {e.state}")
        e.state = "APPROVAL_PENDING"
        e._audit("approval_request")
        return e

    def approve(
        self,
        effect_id: str,
        *,
        approver: str,
        authorization_scope: str,
        payload: Any,
        target: str,
        expires_at: Optional[str] = None,
    ) -> SideEffectEntry:
        e = self._get(effect_id)
        if e.state != "APPROVAL_PENDING":
            raise ValueError(f"cannot approve from {e.state}")
        ph = payload_hash(payload)
        if ph != e.payload_hash or target != e.target:
            e.state = "REJECTED"
            e._audit("approval_mismatch")
            raise ValueError("approval payload or target mismatch")
        e.state = "APPROVED"
        e.approver = approver
        e.authorization_scope = authorization_scope
        e.issued_at = _now()
        e.expires_at = expires_at
        e._audit("approval")
        return e

    def begin_execution(self, effect_id: str, payload: Any, target: str) -> SideEffectEntry:
        e = self._get(effect_id)
        if e.state != "APPROVED":
            raise ValueError(f"cannot execute from {e.state}")
        ph = payload_hash(payload)
        if ph != e.payload_hash or target != e.target:
            e.state = "REJECTED"
            e._audit("pre_dispatch_mismatch")
            raise ValueError("pre-dispatch check failed")
        e.state = "EXECUTING"
        e._audit("dispatch")
        return e

    def mark_unknown(self, effect_id: str) -> SideEffectEntry:
        e = self._get(effect_id)
        if e.state not in {"EXECUTING", "APPROVED"}:
            raise ValueError(f"cannot mark UNKNOWN from {e.state}")
        e.state = "UNKNOWN"
        e._audit("timeout_or_ambiguous")
        return e

    def confirm(
        self,
        effect_id: str,
        *,
        verifier_id: str,
        provider_acknowledgement: Dict[str, Any],
    ) -> SideEffectEntry:
        e = self._get(effect_id)
        if e.state not in {"EXECUTING", "UNKNOWN"}:
            raise ValueError(f"cannot confirm from {e.state}")
        e.state = "CONFIRMED"
        e.verifier_id = verifier_id
        e.provider_acknowledgement = provider_acknowledgement
        e._audit("verification")
        return e

    def fail(self, effect_id: str, reason: str = "rejected") -> SideEffectEntry:
        e = self._get(effect_id)
        if e.state in TERMINAL:
            raise ValueError(f"already terminal: {e.state}")
        e.state = "FAILED"
        e._audit(reason)
        return e

    def reconcile(self, effect_id: str, found: bool, acknowledgement: Optional[Dict[str, Any]] = None) -> SideEffectEntry:
        e = self._get(effect_id)
        if e.state != "UNKNOWN":
            raise ValueError("reconcile only from UNKNOWN")
        if found and acknowledgement:
            return self.confirm(effect_id, verifier_id="reconciler", provider_acknowledgement=acknowledgement)
        e.state = "FAILED"
        e._audit("reconcile_absent")
        return e

    def get(self, effect_id: str) -> Optional[SideEffectEntry]:
        return self._by_effect.get(effect_id)

    def get_by_idempotency(self, key: str) -> Optional[SideEffectEntry]:
        eid = self._by_idem.get(key)
        return self._by_effect.get(eid) if eid else None

    def _get(self, effect_id: str) -> SideEffectEntry:
        e = self._by_effect.get(effect_id)
        if e is None:
            raise KeyError(f"unknown effect_id: {effect_id}")
        return e
