"""Core regression tests for MFR Adaptive Intelligence Core Pro."""
from pathlib import Path
import json
import math
import pytest
from mfr_core_pro import (
    Evidence,
    IntelligenceRecord,
    VERSION,
    fingerprint,
    validate_analysis_report,
    analyze_json,
    main,
)


def test_version_exposed():
    assert VERSION and isinstance(VERSION, str)
    assert "+pro" in VERSION


def test_insufficient_evidence():
    rec = IntelligenceRecord(question="Q?", evidence=[])
    r = rec.analyze()
    assert r["status"] == "INSUFFICIENT_EVIDENCE"
    assert r["stability"] == "unstable"
    assert r["expected_utility"] == 0.0
    assert isinstance(r["ranked_actions"], list) and len(r["ranked_actions"]) >= 1


def test_provisional_finding_high_support():
    rec = IntelligenceRecord(
        question="Is X true?",
        evidence=[
            Evidence("yes", "src-a", 0.95, independent=True),
            Evidence("yes", "src-b", 0.92, independent=True),
            Evidence("yes", "src-c", 0.9, independent=True),
        ],
    )
    r = rec.analyze()
    assert r["status"] in ("PROVISIONAL_FINDING", "INSUFFICIENT_EVIDENCE")
    assert 0.0 <= r["confidence"] <= 1.0
    assert 0.0 <= r["decision_confidence"] <= 1.0
    assert r["stability"] in ("stable", "provisional", "unstable")
    assert len(r["fingerprint"]) == 64


def test_conflicting_or_low():
    rec = IntelligenceRecord(
        question="State?",
        evidence=[
            Evidence("A", "s1", 0.7),
            Evidence("B", "s2", 0.7),
        ],
    )
    r = rec.analyze()
    assert r["status"] in ("CONFLICTING_EVIDENCE", "INSUFFICIENT_EVIDENCE", "PROVISIONAL_FINDING")


def test_sample_record_loads_and_analyzes():
    with open("sample_record.json") as f:
        raw = f.read()
    r = analyze_json(raw)
    assert "status" in r
    assert "fingerprint" in r
    assert validate_analysis_report(r) == []


def test_cli_version():
    assert main(["--version"]) == 0


def test_cli_help():
    # argparse --help exits with SystemExit(0)
    with pytest.raises(SystemExit) as ei:
        main(["--help"])
    assert ei.value.code == 0


def test_cli_demo_runs():
    assert main(["demo"]) == 0


def test_fingerprint_deterministic():
    a = fingerprint("q", ["c1", "c2"], 0.5)
    b = fingerprint("q", ["c2", "c1"], 0.5)
    assert a == b
    assert len(a) == 64


def test_clamp_and_bad_reliability():
    with pytest.raises(ValueError):
        Evidence("c", "s", reliability=1.5)
    with pytest.raises(ValueError):
        Evidence("c", "s", reliability=float("nan"))
    e = Evidence("c", "s", 0.8, weight=2.0)
    assert e.reliability == 0.8


def test_decision_layer_fields():
    rec = IntelligenceRecord(
        question="Ready?",
        evidence=[Evidence("yes", "a", 0.9), Evidence("yes", "b", 0.88)],
    )
    r = rec.analyze()
    for k in ("expected_utility", "risk_adjusted_confidence", "ranked_actions", "decision_confidence", "stability"):
        assert k in r
    assert validate_analysis_report(r) == []


def test_from_json_rejects_oversized():
    big = "x" * 1_000_001
    with pytest.raises(ValueError):
        IntelligenceRecord.from_json(big)


def test_from_json_rejects_bad_root():
    with pytest.raises(ValueError):
        IntelligenceRecord.from_json("[]")


def test_independence_penalty_lowers_weight():
    e_ind = Evidence("yes", "a", 0.9, independent=True, weight=1.0)
    e_dep = Evidence("yes", "b", 0.9, independent=False, weight=1.0)
    rec1 = IntelligenceRecord(question="Q", evidence=[e_ind, e_ind])
    rec2 = IntelligenceRecord(question="Q", evidence=[e_dep, e_dep])
    r1 = rec1.analyze()
    r2 = rec2.analyze()
    # Dependent evidence should not produce a higher mean than independent
    assert r1["confidence"] >= r2["confidence"]


def test_cli_with_sample_file(tmp_path):
    src = Path("sample_record.json")
    assert src.exists()
    code = main([str(src)])
    assert code == 0


def test_validate_report_detects_missing_key():
    bad = {"status": "INSUFFICIENT_EVIDENCE"}
    v = validate_analysis_report(bad)
    assert any("missing" in x for x in v)
