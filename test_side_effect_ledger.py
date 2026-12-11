#!/usr/bin/env python3
"""Regression tests for SideEffectLedger (RFC-0003 contract)."""

import pytest
from side_effect_ledger import SideEffectLedger, payload_hash


def test_propose_and_idempotent_reuse():
    led = SideEffectLedger()
    p = {"msg": "hello"}
    e1 = led.propose("send_message", "channel:ops", p, requester="agent")
    e2 = led.propose("send_message", "channel:ops", p, idempotency_key=e1.idempotency_key)
    assert e1.effect_id == e2.effect_id
    assert e1.state == "PROPOSED"
    assert led.get_by_idempotency(e1.idempotency_key) is e1


def test_idempotency_collision_rejected():
    led = SideEffectLedger()
    e = led.propose("send", "t1", {"a": 1}, idempotency_key="k1")
    with pytest.raises(ValueError, match="collision"):
        led.propose("send", "t1", {"a": 2}, idempotency_key="k1")


def test_full_happy_path():
    led = SideEffectLedger()
    payload = {"text": "ok"}
    e = led.propose("send_message", "channel:ops", payload)
    led.request_approval(e.effect_id)
    led.approve(e.effect_id, approver="human", authorization_scope="send", payload=payload, target="channel:ops")
    led.begin_execution(e.effect_id, payload, "channel:ops")
    led.confirm(e.effect_id, verifier_id="v1", provider_acknowledgement={"id": "m1"})
    assert e.state == "CONFIRMED"
    assert e.verifier_id == "v1"
    assert any(a["event"] == "verification" for a in e.audit_events)


def test_timeout_produces_unknown_not_failed():
    led = SideEffectLedger()
    payload = {"x": 1}
    e = led.propose("write", "db:1", payload)
    led.request_approval(e.effect_id)
    led.approve(e.effect_id, approver="h", authorization_scope="w", payload=payload, target="db:1")
    led.begin_execution(e.effect_id, payload, "db:1")
    led.mark_unknown(e.effect_id)
    assert e.state == "UNKNOWN"
    assert led.get(e.effect_id).state == "UNKNOWN"


def test_approval_mismatch_rejects():
    led = SideEffectLedger()
    e = led.propose("act", "tgt", {"a": 1})
    led.request_approval(e.effect_id)
    with pytest.raises(ValueError, match="mismatch"):
        led.approve(e.effect_id, approver="h", authorization_scope="s", payload={"a": 2}, target="tgt")
    assert e.state == "REJECTED"


def test_reconcile_unknown_to_confirmed():
    led = SideEffectLedger()
    payload = {"v": True}
    e = led.propose("create", "res", payload)
    led.request_approval(e.effect_id)
    led.approve(e.effect_id, approver="h", authorization_scope="c", payload=payload, target="res")
    led.begin_execution(e.effect_id, payload, "res")
    led.mark_unknown(e.effect_id)
    led.reconcile(e.effect_id, found=True, acknowledgement={"rid": "r1"})
    assert e.state == "CONFIRMED"


def test_reconcile_unknown_to_failed():
    led = SideEffectLedger()
    e = led.propose("del", "res", {})
    led.request_approval(e.effect_id)
    led.approve(e.effect_id, approver="h", authorization_scope="d", payload={}, target="res")
    led.begin_execution(e.effect_id, {}, "res")
    led.mark_unknown(e.effect_id)
    led.reconcile(e.effect_id, found=False)
    assert e.state == "FAILED"


def test_payload_hash_stable():
    h1 = payload_hash({"b": 2, "a": 1})
    h2 = payload_hash({"a": 1, "b": 2})
    assert h1 == h2
    assert len(h1) == 64
