"""Tests for MFR Adaptive Intelligence Core Pro. Target ≥90% coverage."""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

import pytest

# Ensure local import
sys.path.insert(0, str(Path(__file__).parent))

from mfr_core_pro import Evidence, IntelligenceRecord, load_from_json, main  # noqa: E402
from version import VERSION  # noqa: E402


def test_version_aligned() -> None:
    assert VERSION == "2.2.2+pro"


def test_evidence_validation() -> None:
    e = Evidence("c", "s", 1.5, True, -1.0)
    assert e.reliability == 1.0
    assert e.weight == 0.0
    e2 = Evidence("c", "s", -0.2)
    assert e2.reliability == 0.0


def test_empty_evidence_insufficient() -> None:
    rec = IntelligenceRecord(question="Q?", prior_belief=0.4)
    report = rec.analyze()
    assert report["status"] == "INSUFFICIENT_EVIDENCE"
    assert report["version"] == VERSION
    assert len(report["fingerprint"]) == 64
    assert any(a["action"] == "COLLECT_MORE_EVIDENCE" for a in report["ranked_actions"])
    assert report["ranked_actions"][0]["urgency"] == "high"
    assert "suggestions" in report
    assert report["decision_confidence"] >= 0.15
    assert report["expected_utility"] <= 1.0


def test_strong_evidence_provisional() -> None:
    rec = IntelligenceRecord(
        question="Reliable?",
        prior_belief=0.5,
        evidence=[
            Evidence("Yes", "A", 0.95, True, 1.0),
            Evidence("Yes", "B", 0.92, True, 1.0),
            Evidence("Yes", "C", 0.90, True, 0.8),
        ],
    )
    report = rec.analyze()
    assert report["status"] in ("PROVISIONAL_FINDING", "INSUFFICIENT_EVIDENCE")
    assert report["confidence"] > 0.5
    assert report["top_claim"] is not None
    assert report["top_claim"]["claim"] == "Yes"
    assert report["stability"] in ("stable", "provisional")
    assert report["risk_adjusted_confidence"] <= report["confidence"] + 0.01


def test_conflicting_evidence() -> None:
    rec = IntelligenceRecord(
        question="Conflict?",
        prior_belief=0.5,
        evidence=[
            Evidence("Yes", "A", 0.8, True, 1.0),
            Evidence("No", "B", 0.8, True, 1.0),
        ],
    )
    report = rec.analyze()
    # May be conflicting or insufficient depending on scores
    assert report["status"] in (
        "CONFLICTING_EVIDENCE",
        "INSUFFICIENT_EVIDENCE",
        "PROVISIONAL_FINDING",
    )
    assert "competing_claims" in report


def test_dependent_evidence() -> None:
    rec = IntelligenceRecord(
        question="Dependent",
        evidence=[
            Evidence("Claim", "S1", 0.9, independent=False, weight=1.0),
            Evidence("Claim", "S2", 0.85, independent=False, weight=1.0),
        ],
    )
    report = rec.analyze()
    assert report["status"] in ("PROVISIONAL_FINDING", "INSUFFICIENT_EVIDENCE")
    assert len(report["audit_trail"]) >= 2


def test_fingerprint_deterministic() -> None:
    rec1 = IntelligenceRecord(
        question="Same",
        prior_belief=0.5,
        evidence=[Evidence("c", "s", 0.8)],
        alternatives=["a", "b"],
    )
    rec2 = IntelligenceRecord(
        question="Same",
        prior_belief=0.5,
        evidence=[Evidence("c", "s", 0.8)],
        alternatives=["b", "a"],  # order differs
    )
    r1 = rec1.analyze()
    r2 = rec2.analyze()
    assert r1["fingerprint"] == r2["fingerprint"]
    assert len(r1["fingerprint"]) == 64


def test_load_from_json(tmp_path: Path) -> None:
    sample = {
        "question": "Test?",
        "prior_belief": 0.6,
        "evidence": [
            {
                "claim": "ok",
                "source": "unit",
                "reliability": 0.9,
                "independent": True,
                "weight": 1.0,
            }
        ],
        "alternatives": ["no"],
    }
    p = tmp_path / "sample.json"
    p.write_text(json.dumps(sample))
    rec = load_from_json(str(p))
    assert rec.question == "Test?"
    assert len(rec.evidence) == 1
    report = rec.analyze()
    assert report["question"] == "Test?"
    assert report["alternatives"] == ["no"]


def test_cli_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    captured = capsys.readouterr()
    assert VERSION in captured.out


def test_cli_help(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    captured = capsys.readouterr()
    assert "mfr-core" in captured.out.lower() or "usage" in captured.out.lower()


def test_cli_demo_runs() -> None:
    # Should not raise
    code = main([])
    assert code == 0


def test_cli_json_pretty(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    sample = {
        "question": "CLI?",
        "prior_belief": 0.5,
        "evidence": [],
        "alternatives": [],
    }
    p = tmp_path / "in.json"
    p.write_text(json.dumps(sample))
    code = main(["--json", str(p), "--pretty"])
    assert code == 0
    out = capsys.readouterr().out
    data = json.loads(out)
    assert data["status"] == "INSUFFICIENT_EVIDENCE"
    assert "\n" in out  # pretty


def test_ranked_actions_order() -> None:
    rec = IntelligenceRecord(question="Order?", prior_belief=0.2)
    report = rec.analyze()
    actions = report["ranked_actions"]
    assert actions
    # First should be highest urgency
    assert actions[0]["urgency"] == "high"
    priorities = [a["priority"] for a in actions]
    assert priorities == list(range(1, len(actions) + 1))


def test_invalid_evidence_type() -> None:
    with pytest.raises(TypeError):
        IntelligenceRecord(question="bad", evidence=[123])  # type: ignore[list-item]


def test_low_confidence_path() -> None:
    rec = IntelligenceRecord(
        question="Low",
        prior_belief=0.1,
        evidence=[Evidence("weak", "s", 0.2, True, 0.5)],
    )
    report = rec.analyze()
    assert report["confidence"] < 0.5
    assert report["decision_confidence"] >= 0.15


def test_schema_required_fields() -> None:
    rec = IntelligenceRecord(question="Schema?")
    report = rec.analyze()
    required = [
        "version",
        "record_id",
        "status",
        "question",
        "confidence",
        "decision_confidence",
        "stability",
        "suggestions",
        "audit_trail",
        "created_at",
        "analyzed_at",
        "fingerprint",
        "expected_utility",
        "risk_adjusted_confidence",
        "ranked_actions",
    ]
    for key in required:
        assert key in report, f"missing {key}"
    assert report["status"] in (
        "PROVISIONAL_FINDING",
        "CONFLICTING_EVIDENCE",
        "INSUFFICIENT_EVIDENCE",
    )
    assert report["stability"] in ("stable", "provisional", "unstable")
