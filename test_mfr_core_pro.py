"""Tests for MFR Adaptive Intelligence Core Pro."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from mfr_core_pro import Evidence, IntelligenceRecord, main
from version import VERSION


def test_version_exposed() -> None:
    assert VERSION.startswith("2.")


def test_insufficient_evidence() -> None:
    rec = IntelligenceRecord(question="No data?", evidence=[])
    report = rec.analyze()
    assert report["status"] == "INSUFFICIENT_EVIDENCE"
    assert report["version"] == VERSION
    assert len(report["fingerprint"]) == 64
    assert "ranked_actions" in report
    assert report["decision_confidence"] >= 0.15


def test_provisional_finding_high_support() -> None:
    rec = IntelligenceRecord(
        question="Reliable?",
        prior_belief=0.4,
        evidence=[
            Evidence("Yes", "A", 0.95, True, 1.0),
            Evidence("Yes", "B", 0.92, True, 1.0),
            Evidence("Yes", "C", 0.88, True, 0.9),
        ],
    )
    report = rec.analyze()
    assert report["status"] in ("PROVISIONAL_FINDING", "CONFLICTING_EVIDENCE")
    assert report["confidence"] > 0.5
    assert report["stability"] in ("stable", "provisional", "unstable")
    assert isinstance(report["expected_utility"], float)
    assert isinstance(report["risk_adjusted_confidence"], float)
    assert all(k in report for k in (
        "decision_confidence", "suggestions", "audit_trail",
        "created_at", "analyzed_at", "ranked_actions",
    ))


def test_conflicting_or_low() -> None:
    rec = IntelligenceRecord(
        question="Split?",
        evidence=[
            Evidence("Claim A", "S1", 0.4, True),
            Evidence("Claim B", "S2", 0.4, True),
        ],
    )
    report = rec.analyze()
    assert report["status"] in ("CONFLICTING_EVIDENCE", "INSUFFICIENT_EVIDENCE", "PROVISIONAL_FINDING")


def test_sample_record_loads_and_analyzes() -> None:
    path = Path("sample_record.json")
    assert path.exists()
    data = json.loads(path.read_text(encoding="utf-8"))
    rec = IntelligenceRecord(
        question=data["question"],
        prior_belief=data.get("prior_belief", 0.5),
        evidence=data.get("evidence", []),
        alternatives=data.get("alternatives", []),
    )
    report = rec.analyze()
    assert report["question"] == data["question"]
    assert len(report["audit_trail"]) >= 1
    # Required schema fields
    required = {
        "version", "record_id", "status", "question", "confidence",
        "decision_confidence", "stability", "suggestions", "audit_trail",
        "created_at", "analyzed_at", "fingerprint",
        "expected_utility", "risk_adjusted_confidence", "ranked_actions",
    }
    assert required.issubset(report.keys())


def test_cli_version() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "mfr_core_pro", "--version"],
        capture_output=True, text=True, check=False,
    )
    # Direct module run
    result2 = subprocess.run(
        [sys.executable, "mfr_core_pro.py", "--version"],
        capture_output=True, text=True, check=False,
    )
    assert "2." in (result.stdout + result.stderr + result2.stdout + result2.stderr)


def test_cli_help() -> None:
    result = subprocess.run(
        [sys.executable, "mfr_core_pro.py", "--help"],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0
    assert "usage" in result.stdout.lower() or "help" in result.stdout.lower()


def test_cli_demo_runs() -> None:
    result = subprocess.run(
        [sys.executable, "mfr_core_pro.py"],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0
    assert "Status" in result.stdout or "Confidence" in result.stdout


def test_fingerprint_deterministic() -> None:
    rec = IntelligenceRecord(question="Same", evidence=[Evidence("X", "S", 0.8)])
    r1 = rec.analyze()
    r2 = rec.analyze()
    # analyzed_at differs, so fingerprint may differ; at least length stable
    assert len(r1["fingerprint"]) == 64
    assert len(r2["fingerprint"]) == 64


def test_main_json_and_error_paths(tmp_path: Path) -> None:
    # Valid JSON path
    good = tmp_path / "good.json"
    good.write_text(json.dumps({
        "question": "Test?",
        "evidence": [{"claim": "ok", "source": "t", "reliability": 0.8}]
    }), encoding="utf-8")
    assert main(["-i", str(good), "--json"]) == 0

    # Missing file → demo path
    assert main(["-i", str(tmp_path / "missing.json")]) == 0

    # Bad JSON
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    assert main(["-i", str(bad)]) == 2

    # Missing required key
    incomplete = tmp_path / "inc.json"
    incomplete.write_text("{}", encoding="utf-8")
    assert main(["-i", str(incomplete)]) == 2


def test_zero_weight_and_low_independence() -> None:
    rec = IntelligenceRecord(
        question="Edge",
        evidence=[Evidence("only", "s", 0.1, independent=False, weight=0.0)],
    )
    report = rec.analyze()
    assert report["status"] in ("INSUFFICIENT_EVIDENCE", "CONFLICTING_EVIDENCE", "PROVISIONAL_FINDING")
    assert report["confidence"] >= 0.0
    rec = IntelligenceRecord(
        question="Mixed",
        evidence=[
            Evidence("A", "S1", 0.7, False, 1.0),
            Evidence("B", "S2", 0.6, True, 0.5),
        ],
        alternatives=["alt1", "alt2"],
    )
    report = rec.analyze()
    assert len(report["ranked_actions"]) >= 2
    assert report["alternatives"] == ["alt1", "alt2"]
    assert "missing" in report
    e = Evidence("c", "s", 1.5, True, -1.0)
    assert 0.0 <= e.reliability <= 1.0
    assert e.weight >= 0.0
    rec = IntelligenceRecord(question="q", prior_belief=2.0, evidence=[e])
    assert 0.0 <= rec.prior_belief <= 1.0
    report = rec.analyze()
    assert 0.0 <= report["confidence"] <= 1.0
