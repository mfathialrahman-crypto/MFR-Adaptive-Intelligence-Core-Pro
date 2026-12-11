#!/usr/bin/env python3
"""
Reference implementation of the FathiMind externally verified side-effect ledger.
Pure Python, zero dependencies. Enforces the state machine from RFC-0003 / side_effect.schema.json.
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

TERMINAL_STATES = frozenset({"CONFIRMED", "REJECTED", "FAILED"})


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canonical_hash(payload: Any) -> str:
    """SHA-256 of canonical JSON representation."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return sha256(canonical.encode("utf-8")).hexdigest()


@dataclass
class SideEffectRecord:
    effect_id: str
    idempotency_key: str
    state: str
    action_type: str
    target: str
    payload_hash: str
    created_at: str
    updated_at: str
    evidence_snapshot_hash: Optional[str] = None
    policy_version: Optional[str] = None
    requester: Optional[str] = None
    approver: Optional[str] = None
    authorization_scope: Optional[str] = None
    issued_at: Optional[str] = None
    expires_at: Optional[str] = None
    provider_acknowledgement: Optional[Dict[str, Any]] = None
    verifier_id: Optional[str] = None
    reconciliation_notes: Optional[str] = None
    audit_events: List[Dict[str, Any]] = field(default_factory=list)
    retry_of: Optional[str] = None

    def __post_init__(self) -> None:
        if self.state not in VALID_STATES:
            raise ValueError(f"invalid state: {self.state}")
        if not self.effect_id or not self.idempotency_key:
            raise ValueError("effect_id and idempotency_key required")

    def _audit(self, event: str, actor: Optional[str] = None, details: Optional[Dict[str, Any]] = None) -> None:
        self.audit_events.append({
            "event": event,
            "timestamp": _utc_now(),
            "actor": actor,
            "details": details or {},
        })
        self.updated_at = _utc_now()

    def to_dict(self) -> Dict[str, Any]:
        d = {k: v for k, v in self.__dict__.items() if v is not None}
        return d


class SideEffectLedger:
    """In-memory reference ledger. Persist externally if needed."""

    def __init__(self) -> None:
        self._records: Dict[str, SideEffectRecord] = {}
        self._by_idempotency: Dict[str, str] = {}

    def propose(
        self,
        action_type: str,
        target: str,
        payload: Any,
        requester: str,
        idempotency_key: Optional[str] = None,
        policy_version: Optional[str] = None,
        evidence_snapshot: Optional[Any] = None,
    ) -> SideEffectRecord:
        key = idempotency_key or str(uuid.uuid4())
        if key in self._by_idempotency:
            existing = self._records[self._by_idempotency[key]]
            if existing.state not in TERMINAL_STATES:
                raise ValueError(f"idempotency_key already active: {key}")
        payload_hash = _canonical_hash(payload)
        evidence_hash = _canonical_hash(evidence_snapshot) if evidence_snapshot is not None else None
        now = _utc_now()
        rec = SideEffectRecord(
            effect_id=str(uuid.uuid4()),
            idempotency_key=key,
            state="PROPOSED",
            action_type=action_type,
            target=target,
            payload_hash=payload_hash,
            created_at=now,
            updated_at=now,
            requester=requester,
            policy_version=policy_version,
            evidence_snapshot_hash=evidence_hash,
        )
        rec._audit("propose", actor=requester)
        self._records[rec.effect_id] = rec
        self._by_idempotency[key] = rec.effect_id
        return rec

    def request_approval(self, effect_id: str) -> SideEffectRecord:
        rec = self._require(effect_id)
        if rec.state != "PROPOSED":
            raise ValueError(f"cannot request approval from {rec.state}")
        rec.state = "APPROVAL_PENDING"
        rec._audit("approval_requested")
        return rec

    def approve(
        self,
        effect_id: str,
        approver: str,
        authorization_scope: str,
        expires_at: str,
        expected_payload_hash: str,
    ) -> SideEffectRecord:
        rec = self._require(effect_id)
        if rec.state not in ("PROPOSED", "APPROVAL_PENDING"):
            raise ValueError(f"cannot approve from {rec.state}")
        if rec.payload_hash != expected_payload_hash:
            raise ValueError("payload hash mismatch — approval invalidated")
        rec.state = "APPROVED"
        rec.approver = approver
        rec.authorization_scope = authorization_scope
        rec.issued_at = _utc_now()
        rec.expires_at = expires_at
        rec._audit("approved", actor=approver)
        return rec

    def begin_execution(self, effect_id: str, actor: str) -> SideEffectRecord:
        rec = self._require(effect_id)
        if rec.state != "APPROVED":
            raise ValueError(f"cannot execute from {rec.state}")
        if rec.expires_at and rec.expires_at < _utc_now():
            rec.state = "REJECTED"
            rec._audit("rejected_expired", actor=actor)
            raise ValueError("approval expired")
        rec.state = "EXECUTING"
        rec._audit("dispatch", actor=actor)
        return rec

    def confirm(
        self,
        effect_id: str,
        verifier_id: str,
        provider_acknowledgement: Dict[str, Any],
    ) -> SideEffectRecord:
        """Only a verifier may call this. Executor claims are insufficient."""
        rec = self._require(effect_id)
        if rec.state not in ("EXECUTING", "UNKNOWN"):
            raise ValueError(f"cannot confirm from {rec.state}")
        if not provider_acknowledgement:
            raise ValueError("provider_acknowledgement required for CONFIRMED")
        rec.state = "CONFIRMED"
        rec.verifier_id = verifier_id
        rec.provider_acknowledgement = provider_acknowledgement
        rec._audit("verified", actor=verifier_id, details={"ack": True})
        return rec

    def mark_unknown(self, effect_id: str, notes: str = "") -> SideEffectRecord:
        """Timeout or lost response after possible acceptance."""
        rec = self._require(effect_id)
        if rec.state != "EXECUTING":
            raise ValueError(f"cannot mark UNKNOWN from {rec.state}")
        rec.state = "UNKNOWN"
        rec.reconciliation_notes = notes
        rec._audit("unknown", details={"notes": notes})
        return rec

    def fail(self, effect_id: str, reason: str) -> SideEffectRecord:
        rec = self._require(effect_id)
        if rec.state in TERMINAL_STATES:
            raise ValueError(f"already terminal: {rec.state}")
        rec.state = "FAILED"
        rec.reconciliation_notes = reason
        rec._audit("failed", details={"reason": reason})
        return rec

    def reject(self, effect_id: str, reason: str) -> SideEffectRecord:
        rec = self._require(effect_id)
        if rec.state in TERMINAL_STATES:
            raise ValueError(f"already terminal: {rec.state}")
        rec.state = "REJECTED"
        rec.reconciliation_notes = reason
        rec._audit("rejected", details={"reason": reason})
        return rec

    def reconcile(
        self,
        effect_id: str,
        verifier_id: str,
        outcome: str,
        notes: str = "",
        acknowledgement: Optional[Dict[str, Any]] = None,
    ) -> SideEffectRecord:
        """Resolve UNKNOWN via independent check. outcome: 'confirmed' or 'failed'."""
        rec = self._require(effect_id)
        if rec.state != "UNKNOWN":
            raise ValueError("reconcile only from UNKNOWN")
        if outcome == "confirmed":
            if not acknowledgement:
                raise ValueError("acknowledgement required to promote to CONFIRMED")
            return self.confirm(effect_id, verifier_id, acknowledgement)
        if outcome == "failed":
            rec.state = "FAILED"
            rec.reconciliation_notes = notes
            rec.verifier_id = verifier_id
            rec._audit("reconciled_failed", actor=verifier_id, details={"notes": notes})
            return rec
        raise ValueError("outcome must be 'confirmed' or 'failed'")

    def get(self, effect_id: str) -> Optional[SideEffectRecord]:
        return self._records.get(effect_id)

    def get_by_idempotency(self, key: str) -> Optional[SideEffectRecord]:
        eid = self._by_idempotency.get(key)
        return self._records.get(eid) if eid else None

    def _require(self, effect_id: str) -> SideEffectRecord:
        rec = self._records.get(effect_id)
        if not rec:
            raise KeyError(f"unknown effect_id: {effect_id}")
        return rec

    def unknown_count(self) -> int:
        return sum(1 for r in self._records.values() if r.state == "UNKNOWN")
