"""Regression tests for the bounded, stateless Cloudflare HTTP contract."""

from __future__ import annotations

import json
from pathlib import Path

import cloudflare.contract as contract
from cloudflare.contract import (
    MAX_REQUEST_BYTES,
    analyze_request,
    health_payload,
    validate_request_metadata,
)
from version import VERSION


def valid_record() -> str:
    return json.dumps(
        {
            "question": "Does the Core Pro analysis contract work?",
            "evidence": [
                {
                    "claim": "The request passes validation",
                    "source": "fixture-a",
                    "reliability": 0.95,
                    "independent": True,
                },
                {
                    "claim": "The request passes validation",
                    "source": "fixture-b",
                    "reliability": 0.90,
                    "independent": True,
                },
            ],
        }
    )


def test_health_payload_contains_only_service_metadata():
    payload = health_payload()
    assert payload == {
        "status": "ok",
        "service": "mfr-adaptive-intelligence-core-pro",
        "api_version": "v1",
        "engine_version": VERSION,
    }


def test_valid_json_uses_the_real_core_pro_engine():
    body = valid_record()
    status, payload = analyze_request(
        body,
        "application/json; charset=utf-8",
        str(len(body.encode("utf-8"))),
    )
    assert status == 200
    assert payload["version"] == VERSION
    assert payload["question"] == "Does the Core Pro analysis contract work?"
    assert payload["status"] in {
        "PROVISIONAL_FINDING",
        "CONFLICTING_EVIDENCE",
        "INSUFFICIENT_EVIDENCE",
    }


def test_rejects_non_json_content_type():
    status, payload = analyze_request(valid_record(), "text/plain", None)
    assert status == 415
    assert payload["error"] == "unsupported_media_type"


def test_rejects_missing_content_length_before_body_read():
    result = validate_request_metadata("application/json", None)
    assert result == (411, {"error": "content_length_required"})


def test_rejects_blank_content_length_before_body_read():
    result = validate_request_metadata("application/json", "   ")
    assert result == (411, {"error": "content_length_required"})


def test_rejects_malformed_content_length():
    for value in ("-1", "+1", "1.5", "١٢"):
        result = validate_request_metadata("application/json", value)
        assert result == (400, {"error": "invalid_content_length"})


def test_rejects_arbitrarily_long_content_length_without_integer_overflow():
    result = validate_request_metadata("application/json", "9" * 5000)
    assert result is not None
    assert result[0] == 413
    assert result[1]["error"] == "request_too_large"


def test_rejects_content_length_above_limit_before_body_read():
    result = validate_request_metadata("application/json", str(MAX_REQUEST_BYTES + 1))
    assert result is not None
    assert result[0] == 413


def test_rejects_actual_body_above_limit_even_if_declared_length_is_smaller():
    body = " " * (MAX_REQUEST_BYTES + 1)
    status, payload = analyze_request(
        body, "application/json", str(MAX_REQUEST_BYTES)
    )
    assert status == 413
    assert payload["error"] == "request_too_large"


def test_rejects_mismatched_content_length():
    body = valid_record()
    status, payload = analyze_request(
        body, "application/json", str(len(body.encode("utf-8")) + 1)
    )
    assert status == 400
    assert payload["error"] == "content_length_mismatch"


def test_accepts_zero_padded_content_length():
    body = valid_record()
    padded_length = ("0" * 8) + str(len(body.encode("utf-8")))
    status, payload = analyze_request(body, "application/json", padded_length)
    assert status == 200
    assert payload["version"] == VERSION


def test_rejects_invalid_json_without_echoing_input():
    secret_like_input = '{"question": "bad", "api_key": "do-not-echo-this"'
    status, payload = analyze_request(
        secret_like_input,
        "application/json",
        str(len(secret_like_input.encode("utf-8"))),
    )
    assert status == 400
    assert payload == {"error": "invalid_request"}
    assert "do-not-echo-this" not in json.dumps(payload)


def test_engine_exception_returns_generic_error_without_details(monkeypatch):
    def fail(_body: str):
        raise RuntimeError("synthetic internal failure")

    monkeypatch.setattr(contract, "analyze_json", fail)
    body = valid_record()
    status, payload = analyze_request(
        body, "application/json", str(len(body.encode("utf-8")))
    )
    assert status == 500
    assert payload == {"error": "analysis_failed"}
    assert "synthetic internal failure" not in json.dumps(payload)


def test_report_validator_exception_returns_generic_error(monkeypatch):
    monkeypatch.setattr(
        contract,
        "analyze_json",
        lambda _body: {"version": VERSION, "question": "synthetic"},
    )

    def fail(_report):
        raise RuntimeError("synthetic validator failure")

    monkeypatch.setattr(contract, "validate_analysis_report", fail)
    body = valid_record()
    status, payload = analyze_request(
        body, "application/json", str(len(body.encode("utf-8")))
    )
    assert status == 500
    assert payload == {"error": "report_validation_failed"}


def test_wranger_config_is_not_publicly_routed_or_secret_bearing():
    config = json.loads((Path(__file__).parent / "wrangler.jsonc").read_text())
    assert config["main"] == "cloudflare/worker.py"
    assert config["workers_dev"] is False
    assert "python_workers" in config["compatibility_flags"]
    assert "routes" not in config
    assert "vars" not in config
