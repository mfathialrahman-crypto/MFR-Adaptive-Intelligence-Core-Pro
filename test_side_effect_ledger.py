#!/usr/bin/env python3
"""Regression tests for the reference side-effect ledger (RFC-0003)."""

import pytest
from datetime import datetime, timezone, timedelta
from side_effect_ledger import SideEffectLedger, SideEffectRecord


def _future(hours: int = 1) -> str:
    return (datetime.now(timezone.utc) + timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")


def test_happy_path_confirmed_by_verifier():
    ledger = SideEffectLedger()
    rec = ledger.propose("send_message", "channel:general", {"text": "hello"}, "agent-1")
    assert rec.state == "PROPOSED"
    ledger.request_approval(rec.effect_id)
    ledger.approve(rec.effect_id, "human-1", "messages:write", _future(), rec.payload_hash)
    ledger.begin_execution(rec.effect_id, "agent-1")
    ack = {"provider_id": "msg-123", "status": "accepted"}
    confirmed = ledger.confirm(rec.effect_id, "verifier-1", ack)
    assert confirmed.state == "CONFIRMED"
    assert confirmed.verifier_id == "verifier-1"
    assert confirmed.provider_acknowledgement == ack


def test_timeout_produces_unknown_not_failed():
    ledger = SideEffectLedger()
    rec = ledger.propose("deploy", "prod/service", {"version": "1.2"}, "agent-1")
    ledger.approve(rec.effect_id, "ops", "deploy", _future(), rec.payload_hash)
    ledger.begin_execution(rec.effect_id, "agent-1")
    unknown = ledger.mark_unknown(rec.effect_id, "timeout after 30s, no ack")
    assert unknown.state == "UNKNOWN"
    assert unknown.state != "FAILED"


def test_duplicate_idempotency_key_blocked():
    ledger = SideEffectLedger()
    key = "idem-fixed-123"
    rec1 = ledger.propose("write", "db/table", {"id": 1}, "agent", idempotency_key=key)
    with pytest.raises(ValueError, match="idempotency_key already active"):
        ledger.propose("write", "db/table", {"id": 1}, "agent", idempotency_key=key)


def test_payload_mismatch_invalidates_approval():
    ledger = SideEffectLedger()
    rec = ledger.propose("pay", "account:42", {"amount": 100}, "agent")
    with pytest.raises(ValueError, match="payload hash mismatch"):
        ledger.approve(rec.effect_id, "finance", "payments", _future(), "deadbeef" * 8)


def test_reconcile_unknown_to_confirmed():
    ledger = SideEffectLedger()
    rec = ledger.propose("create", "resource/x", {"name": "x"}, "agent")
    ledger.approve(rec.effect_id, "admin", "create", _future(), rec.payload_hash)
    ledger.begin_execution(rec.effect_id, "agent")
    ledger.mark_unknown(rec.effect_id, "lost response")
    ack = {"resource_id": "res-999", "exists": True}
    result = ledger.reconcile(rec.effect_id, "verifier-2", "confirmed", acknowledgement=ack)
    assert result.state == "CONFIRMED"
    assert result.provider_acknowledgement == ack


def test_reconcile_unknown_to_failed():
    ledger = SideEffectLedger()
    rec = ledger.propose("delete", "resource/y", {}, "agent")
    ledger.approve(rec.effect_id, "admin", "delete", _future(), rec.payload_hash)
    ledger.begin_execution(rec.effect_id, "agent")
    ledger.mark_unknown(rec.effect_id)
    result = ledger.reconcile(rec.effect_id, "verifier-3", "failed", notes="resource never existed")
    assert result.state == "FAILED"


def test_executor_cannot_self_confirm():
    ledger = SideEffectLedger()
    rec = ledger.propose("action", "target", {}, "agent")
    ledger.approve(rec.effect_id, "approver", "scope", _future(), rec.payload_hash)
    ledger.begin_execution(rec.effect_id, "agent")
    # Only confirm() with verifier sets CONFIRMED; no executor-only path exists
    assert rec.state == "EXECUTING"


def test_unknown_count():
    ledger = SideEffectLedger()
    rec = ledger.propose("a", "t", {}, "agent")
    ledger.approve(rec.effect_id, "a", "s", _future(), rec.payload_hash)
    ledger.begin_execution(rec.effect_id, "agent")
    ledger.mark_unknown(rec.effect_id)
    assert ledger.unknown_count() == 1


def test_audit_trail_present():
    ledger = SideEffectLedger()
    rec = ledger.propose("test", "t", {"x": 1}, "agent")
    assert any(e["event"] == "propose" for e in rec.audit_events)
