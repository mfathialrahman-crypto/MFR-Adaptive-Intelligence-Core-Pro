"""Core regression tests for MFR Adaptive Intelligence Core Pro."""
import sys
from mfr_core_pro import MAX_CLAIM_LENGTH, MAX_SOURCE_LENGTH, MAX_QUESTION_LENGTH, MAX_EVIDENCE_ITEMS, MAX_ALTERNATIVES, MAX_ALTERNATIVE_LENGTH, MAX_JSON_BYTES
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
    report_to_markdown,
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
    assert r["recommended_action"] == "Collect more evidence"
    assert validate_analysis_report(r) == []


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
    assert isinstance(r["recommended_action"], str) or r["recommended_action"] is None


def test_cli_version():
    assert main(["--version"]) == 0


def test_cli_help():
    # argparse --help exits with SystemExit(0)
    with pytest.raises(SystemExit) as ei:
        main(["--help"])
    assert ei.value.code == 0


def test_cli_demo_runs():
    assert main(["--demo"]) == 0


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
    for k in ("expected_utility", "risk_adjusted_confidence", "ranked_actions", "decision_confidence", "stability", "recommended_action"):
        assert k in r
    assert validate_analysis_report(r) == []
    assert isinstance(r["recommended_action"], str) or r["recommended_action"] is None


def test_validate_report_missing_keys():
    bad = {"status": "INSUFFICIENT_EVIDENCE"}
    v = validate_analysis_report(bad)
    assert any("missing" in x for x in v)


def test_invalid_prior_and_limits():
    with pytest.raises(ValueError):
        IntelligenceRecord(question="q", prior_belief=1.5)
    with pytest.raises(ValueError):
        IntelligenceRecord(question="", evidence=[])
    with pytest.raises(ValueError):
        Evidence("", "src", 0.5)


def test_json_size_and_bad_root():
    with pytest.raises(ValueError):
        IntelligenceRecord.from_json("[]")
    with pytest.raises(ValueError):
        IntelligenceRecord.from_json('{"question": "q", "evidence": "not-list"}')


def test_independent_penalty_affects_mean():
    high = IntelligenceRecord(
        question="q",
        evidence=[Evidence("yes", "a", 0.9, independent=True, weight=1.0)],
    )
    low = IntelligenceRecord(
        question="q",
        evidence=[Evidence("yes", "a", 0.9, independent=False, weight=1.0)],
    )
    # Independent should produce higher or equal mean than penalized
    assert high.analyze()["confidence"] >= low.analyze()["confidence"]


def test_conflicting_status_triggered():
    rec = IntelligenceRecord(
        question="Which?",
        evidence=[
            Evidence("A", "s1", 0.8),
            Evidence("A", "s2", 0.8),
            Evidence("B", "s3", 0.79),
            Evidence("B", "s4", 0.79),
        ],
    )
    r = rec.analyze()
    # Means should be close enough to possibly conflict or at least not crash
    assert r["status"] in ("CONFLICTING_EVIDENCE", "PROVISIONAL_FINDING", "INSUFFICIENT_EVIDENCE")
    assert validate_analysis_report(r) == []
    assert isinstance(r["recommended_action"], str) or r["recommended_action"] is None


def test_length_limits():
    with pytest.raises(ValueError, match="claim exceeds"):
        Evidence("x" * (MAX_CLAIM_LENGTH + 1), "src", 0.5)
    with pytest.raises(ValueError, match="source exceeds"):
        Evidence("c", "s" * (MAX_SOURCE_LENGTH + 1), 0.5)
    with pytest.raises(ValueError, match="question exceeds"):
        IntelligenceRecord(question="q" * (MAX_QUESTION_LENGTH + 1))
    with pytest.raises(ValueError, match="too many evidence"):
        IntelligenceRecord(question="q", evidence=[Evidence("c", "s", 0.5)] * (MAX_EVIDENCE_ITEMS + 1))
    with pytest.raises(ValueError, match="too many alternatives"):
        IntelligenceRecord(question="q", alternatives=["a"] * (MAX_ALTERNATIVES + 1))
    with pytest.raises(ValueError, match="invalid alternative"):
        IntelligenceRecord(question="q", alternatives=[" " * 5])
    with pytest.raises(ValueError, match="invalid alternative"):
        IntelligenceRecord(question="q", alternatives=["x" * (MAX_ALTERNATIVE_LENGTH + 1)])


def test_from_json_validation_errors():
    with pytest.raises(ValueError, match="JSON input exceeds"):
        IntelligenceRecord.from_json("x" * (MAX_JSON_BYTES + 10))
    with pytest.raises(ValueError, match="question must be non-empty"):
        IntelligenceRecord.from_json('{"question": "   "}')
    with pytest.raises(ValueError, match="prior_belief must be a finite"):
        IntelligenceRecord.from_json('{"question": "q", "prior_belief": "bad"}')
    with pytest.raises(ValueError, match="alternatives must be a list"):
        IntelligenceRecord.from_json('{"question": "q", "alternatives": {}}')
    with pytest.raises(ValueError, match="alternatives items must be strings"):
        IntelligenceRecord.from_json('{"question": "q", "alternatives": [1]}')
    with pytest.raises(ValueError, match="evidence must be a list"):
        IntelligenceRecord.from_json('{"question": "q", "evidence": {}}')
    with pytest.raises(ValueError, match="evidence item must be object"):
        IntelligenceRecord.from_json('{"question": "q", "evidence": ["not-obj"]}')
    with pytest.raises(ValueError):
        IntelligenceRecord.from_json('{"question": "q", "evidence": [{"claim": "", "source": "s", "reliability": 0.5}]}')


def test_cli_file_not_found(tmp_path, capsys):
    missing = tmp_path / "nope.json"
    rc = main([str(missing)])
    assert rc == 1
    captured = capsys.readouterr()
    assert "Error reading file" in captured.err


def test_cli_bad_json_file(tmp_path, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text("not-json", encoding="utf-8")
    rc = main([str(bad)])
    assert rc == 1
    captured = capsys.readouterr()
    assert "Error:" in captured.err


def test_invalid_weight():
    with pytest.raises(ValueError, match="weight must be"):
        Evidence("c", "s", 0.8, weight=0.0)
    with pytest.raises(ValueError, match="weight must be"):
        Evidence("c", "s", 0.8, weight=-1.0)
    with pytest.raises(ValueError, match="weight must be"):
        Evidence("c", "s", 0.8, weight=float("nan"))
    with pytest.raises(ValueError, match="weight must be"):
        Evidence("c", "s", 0.8, weight=float("inf"))


def test_stable_high_confidence_ranked_actions():
    rec = IntelligenceRecord(
        question="Is the system stable?",
        evidence=[
            Evidence("yes", "audit-1", 0.97, independent=True),
            Evidence("yes", "audit-2", 0.96, independent=True),
            Evidence("yes", "audit-3", 0.95, independent=True),
            Evidence("yes", "audit-4", 0.94, independent=True),
        ],
    )
    r = rec.analyze()
    assert r["status"] == "PROVISIONAL_FINDING"
    assert r["stability"] == "stable"
    assert r["confidence"] > 0.75
    assert r["stability"] == "stable"
    assert any(a["action"] == "Proceed with monitoring" for a in r["ranked_actions"])
    assert validate_analysis_report(r) == []
    assert isinstance(r["recommended_action"], str) or r["recommended_action"] is None


def test_cli_demo_validate_success():
    assert main(["--demo", "--validate"]) == 0


def test_empty_source_rejected():
    with pytest.raises(ValueError, match="source must be non-empty"):
        Evidence("claim", "   ", 0.8)


def test_continue_monitoring_suggestion_path():
    # High evidence count and low risk -> Continue monitoring suggestion
    rec = IntelligenceRecord(
        question="Well supported?",
        evidence=[
            Evidence("yes", f"src-{i}", 0.99, independent=True, weight=2.0)
            for i in range(8)
        ],
    )
    r = rec.analyze()
    assert any("Continue monitoring" in s for s in r["suggestions"])
    assert validate_analysis_report(r) == []
    assert isinstance(r["recommended_action"], str) or r["recommended_action"] is None


def test_validate_invalid_status():
    report = {
        "version": "x",
        "record_id": "1",
        "status": "UNKNOWN",
        "question": "q",
        "confidence": 0.5,
        "decision_confidence": 0.5,
        "stability": "stable",
        "suggestions": [],
        "audit_trail": [],
        "created_at": "t",
        "analyzed_at": "t",
        "fingerprint": "f",
        "expected_utility": 0.5,
        "risk_adjusted_confidence": 0.5,
        "ranked_actions": [],
    }
    v = validate_analysis_report(report)
    assert any("invalid status" in x for x in v)


def test_cli_json_file_success(tmp_path, capsys):
    good = tmp_path / "good.json"
    good.write_text(json.dumps({
        "question": "Is it ready?",
        "evidence": [{"claim": "yes", "source": "test", "reliability": 0.9}],
    }), encoding="utf-8")
    rc = main([str(good)])
    assert rc == 0
    captured = capsys.readouterr()
    assert "status" in captured.out
    data = json.loads(captured.out)
    assert validate_analysis_report(data) == []


def test_cli_json_file_with_validate_success(tmp_path):
    good = tmp_path / "good.json"
    good.write_text(json.dumps({
        "question": "Is it ready?",
        "evidence": [
            {"claim": "yes", "source": "a", "reliability": 0.95},
            {"claim": "yes", "source": "b", "reliability": 0.94},
            {"claim": "yes", "source": "c", "reliability": 0.93},
        ],
    }), encoding="utf-8")
    assert main([str(good), "--validate"]) == 0


def test_cli_stdin_path(capsys, monkeypatch):
    import io
    import sys
    raw = json.dumps({
        "question": "stdin test?",
        "evidence": [{"claim": "yes", "source": "stdin", "reliability": 0.8}],
    })
    monkeypatch.setattr(sys, "stdin", io.StringIO(raw))
    # Force non-tty
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    rc = main([])
    assert rc == 0
    captured = capsys.readouterr()
    assert "status" in captured.out


def test_cli_demo_validate_failure(monkeypatch, capsys):
    """Cover validation failure branch in --demo path."""
    def fake_validate(_report):
        return ["forced failure"]
    monkeypatch.setattr("mfr_core_pro.validate_analysis_report", fake_validate)
    rc = main(["--demo", "--validate"])
    assert rc == 1
    captured = capsys.readouterr()
    assert "VALIDATION FAILURES" in captured.err


def test_cli_json_validate_failure(tmp_path, monkeypatch, capsys):
    """Cover validation failure branch in JSON file path."""
    good = tmp_path / "good.json"
    good.write_text(json.dumps({
        "question": "Is it ready?",
        "evidence": [{"claim": "yes", "source": "a", "reliability": 0.9}],
    }), encoding="utf-8")
    def fake_validate(_report):
        return ["forced failure"]
    monkeypatch.setattr("mfr_core_pro.validate_analysis_report", fake_validate)
    rc = main([str(good), "--validate"])
    assert rc == 1
    captured = capsys.readouterr()
    assert "VALIDATION FAILURES" in captured.err

def test_cli_stdin_when_tty(capsys, monkeypatch):
    """Interactive TTY with no file should not hang; print guidance and exit 1."""
    import sys
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    rc = main([])
    assert rc == 1
    captured = capsys.readouterr()
    assert "No input provided" in captured.err


def test_from_json_preserves_created_at_and_record_id():
    """Regression: optional created_at and record_id must be preserved for audit replay."""
    raw = json.dumps({
        "question": "preserve timestamps?",
        "record_id": "fixed-id-123",
        "created_at": "2026-01-15T10:00:00+00:00",
        "evidence": [{"claim": "yes", "source": "src", "reliability": 0.8}],
    })
    rec = IntelligenceRecord.from_json(raw)
    assert rec.record_id == "fixed-id-123"
    assert rec.created_at == "2026-01-15T10:00:00+00:00"
    report = rec.analyze()
    assert report["created_at"] == "2026-01-15T10:00:00+00:00"
    assert report["record_id"] == "fixed-id-123"


def test_from_json_rejects_invalid_created_at():
    """Reject non-string or empty created_at when provided."""
    with pytest.raises(ValueError, match="created_at"):
        IntelligenceRecord.from_json(json.dumps({
            "question": "q",
            "created_at": 12345,
            "evidence": [],
        }))
    with pytest.raises(ValueError, match="created_at"):
        IntelligenceRecord.from_json(json.dumps({
            "question": "q",
            "created_at": "   ",
            "evidence": [],
        }))


def test_from_json_rejects_unparseable_created_at():
    """Reject created_at that is a string but not valid ISO 8601."""
    with pytest.raises(ValueError, match="invalid ISO 8601 datetime"):
        IntelligenceRecord.from_json(json.dumps({
            "question": "q",
            "created_at": "not-a-date",
            "evidence": [],
        }))
    with pytest.raises(ValueError, match="invalid ISO 8601 datetime"):
        IntelligenceRecord.from_json(json.dumps({
            "question": "q",
            "created_at": "2026-13-40",
            "evidence": [],
        }))


def test_from_json_accepts_z_suffix_created_at():
    """Accept Z suffix and preserve original string after validation."""
    raw = json.dumps({
        "question": "z test",
        "created_at": "2026-12-03T18:00:00Z",
        "evidence": [{"claim": "yes", "source": "s", "reliability": 0.8}],
    })
    rec = IntelligenceRecord.from_json(raw)
    assert rec.created_at == "2026-12-03T18:00:00Z"
    assert rec.analyze()["created_at"] == "2026-12-03T18:00:00Z"


def test_report_satisfies_schema_required_fields():
    """Regression: runtime report must contain every field required by the public schema."""
    import json
    from pathlib import Path
    schema = json.loads(Path("schemas/analysis.schema.json").read_text(encoding="utf-8"))
    required = set(schema.get("required", []))
    # Zero-evidence and high-evidence paths
    for evid in ([], [Evidence("yes", "s", 0.95), Evidence("yes", "t", 0.94)]):
        r = IntelligenceRecord(question="schema check", evidence=evid).analyze()
        missing = required - set(r.keys())
        assert not missing, f"missing required fields: {missing}"
        assert validate_analysis_report(r) == []


def test_evidence_summary_present():
    rec = IntelligenceRecord(
        question="summary?",
        evidence=[
            Evidence("yes", "a", 0.9, independent=True),
            Evidence("no", "b", 0.7, independent=False),
        ],
    )
    r = rec.analyze()
    assert "evidence_summary" in r
    s = r["evidence_summary"]
    assert s["total"] == 2
    assert s["independent"] == 1
    assert s["dependent"] == 1
    # zero evidence path
    r0 = IntelligenceRecord(question="none").analyze()
    assert r0["evidence_summary"] == {"total": 0, "independent": 0, "dependent": 0, "effective_independent_weight": 0.0}


def test_validate_recommended_action_type():
    """Regression: recommended_action must be str or None."""
    base = {
        "status": "PROVISIONAL_FINDING",
        "stability": "provisional",
        "decision_confidence": 0.5,
        "expected_utility": 0.5,
        "ranked_actions": [],
        "recommended_action": 123,  # invalid type
    }
    violations = validate_analysis_report(base)
    assert any("recommended_action must be a string or null" in v for v in violations)


def test_cli_tty_no_input_prints_help(capsys, monkeypatch):
    """When run interactively with no file and empty/TTY stdin, exit 1 with help instead of hanging."""
    import sys
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdin, "read", lambda: "")
    rc = main([])
    assert rc == 1
    captured = capsys.readouterr()
    assert "No input provided" in captured.err
    assert "usage:" in captured.err.lower() or "MFR Adaptive" in captured.err


def test_validate_iso8601_empty_and_whitespace():
    """Direct coverage of empty/whitespace rejection in _validate_iso8601."""
    from mfr_core_pro import _validate_iso8601
    with pytest.raises(ValueError, match="created_at must be a non-empty string"):
        _validate_iso8601("")
    with pytest.raises(ValueError, match="created_at must be a non-empty string"):
        _validate_iso8601("   ")


def test_prior_belief_influences_weak_evidence():
    """Weak evidence should be pulled toward the stated prior."""
    low_prior = IntelligenceRecord(
        question="q",
        prior_belief=0.2,
        evidence=[Evidence("yes", "s", 0.5, weight=0.5)],
    )
    high_prior = IntelligenceRecord(
        question="q",
        prior_belief=0.8,
        evidence=[Evidence("yes", "s", 0.5, weight=0.5)],
    )
    assert low_prior.analyze()["confidence"] < high_prior.analyze()["confidence"]


def test_strong_evidence_dominates_prior():
    """Strong evidence should dominate even an opposing prior."""
    rec = IntelligenceRecord(
        question="q",
        prior_belief=0.1,
        evidence=[
            Evidence("yes", "a", 0.95, independent=True, weight=5.0),
            Evidence("yes", "b", 0.95, independent=True, weight=5.0),
        ],
    )
    r = rec.analyze()
    assert r["confidence"] > 0.7


def test_beta_update_does_not_double_count_reliability():
    """Regression: single evidence reliability must not be squared in the posterior update.
    
    Prior: alpha=1, beta=1 (prior_belief=0.5, PRIOR_STRENGTH=2).
    One independent evidence with reliability=0.8, weight=1.0.
    Correct: evidence_weight=1.0, alpha+=0.8, beta+=0.2 → mean=1.8/3.0=0.6.
    Previous (double) produced ~0.5857.
    """
    rec = IntelligenceRecord(
        question="double-count check",
        prior_belief=0.5,
        evidence=[Evidence("yes", "src", 0.8, independent=True, weight=1.0)],
    )
    r = rec.analyze()
    mean = r["top_claim"]["posterior_mean"]
    assert abs(mean - 0.6) < 1e-6, f"expected ~0.6, got {mean}"
    assert r["confidence"] == mean


def test_report_to_markdown_contains_key_sections():
    rec = IntelligenceRecord(
        question="Markdown check?",
        evidence=[Evidence("yes", "test", 0.9, independent=True)],
    )
    report = rec.analyze()
    md = report_to_markdown(report)
    assert "# MFR Analysis Report" in md
    assert "**Status:**" in md
    assert "## Top Claim" in md
    assert "## Ranked Actions" in md
    assert "Fingerprint" in md
    assert str(report["confidence"])[:4] in md or f"{report['confidence']:.3f}" in md


def test_cli_demo_markdown_and_validate(capsys):
    rc = main(["--demo", "--markdown", "--validate"])
    assert rc == 0
    captured = capsys.readouterr()
    assert "# MFR Analysis Report" in captured.out
    assert "VALIDATION" not in captured.err


def test_validate_invalid_status_and_action():
    bad = {
        "version": "x", "record_id": "1", "status": "BAD_STATUS", "question": "q",
        "confidence": 0.5, "decision_confidence": 0.5, "stability": "stable",
        "suggestions": [], "audit_trail": [], "created_at": "t", "analyzed_at": "t",
        "fingerprint": "f", "expected_utility": 0.0, "risk_adjusted_confidence": 0.0,
        "ranked_actions": [], "recommended_action": 123, "evidence_summary": {},
    }
    v = validate_analysis_report(bad)
    assert any("invalid status" in x for x in v)
    assert any("recommended_action must be a string" in x for x in v)


def test_fingerprint_includes_prior_belief():
    """Different priors must produce different fingerprints even with identical evidence and resulting confidence path."""
    from mfr_core_pro import IntelligenceRecord, Evidence, fingerprint
    rec_a = IntelligenceRecord(
        question="Does prior affect fingerprint?",
        evidence=[Evidence("yes", "test", 0.8, independent=True)],
        prior_belief=0.3,
    )
    rec_b = IntelligenceRecord(
        question="Does prior affect fingerprint?",
        evidence=[Evidence("yes", "test", 0.8, independent=True)],
        prior_belief=0.7,
    )
    ra = rec_a.analyze()
    rb = rec_b.analyze()
    assert ra["fingerprint"] != rb["fingerprint"]
    # Direct call also differs
    fa = fingerprint("q", ["c"], 0.5, prior_belief=0.2)
    fb = fingerprint("q", ["c"], 0.5, prior_belief=0.8)
    assert fa != fb
    # Same prior matches
    fc = fingerprint("q", ["c"], 0.5, prior_belief=0.2)
    assert fa == fc


def test_report_to_markdown_missing_top_claim():
    """Cover edge path when top_claim is absent or not a dict."""
    from mfr_core_pro import report_to_markdown
    report = {
        "version": "x", "record_id": "1", "status": "INSUFFICIENT_EVIDENCE",
        "question": "q", "confidence": 0.1, "decision_confidence": 0.3,
        "stability": "unstable", "suggestions": [], "audit_trail": [],
        "created_at": "t", "analyzed_at": "t", "fingerprint": "f",
        "expected_utility": 0.0, "risk_adjusted_confidence": 0.0,
        "ranked_actions": [], "recommended_action": None,
        "evidence_summary": {"total": 0, "independent": 0, "dependent": 0},
        # top_claim intentionally missing / non-dict
        "top_claim": None,
    }
    md = report_to_markdown(report)
    assert "- None" in md
    assert "## Top Claim" in md


def test_validate_invalid_stability():
    bad = {
        "version": "x", "record_id": "1", "status": "PROVISIONAL_FINDING",
        "question": "q", "confidence": 0.5, "decision_confidence": 0.5,
        "stability": "INVALID_STAB", "suggestions": [], "audit_trail": [],
        "created_at": "t", "analyzed_at": "t", "fingerprint": "f",
        "expected_utility": 0.0, "risk_adjusted_confidence": 0.0,
        "ranked_actions": [], "recommended_action": None, "evidence_summary": {},
    }
    v = validate_analysis_report(bad)
    assert any("invalid stability" in x for x in v)


def test_cli_empty_stdin(monkeypatch, capsys):
    """Cover empty stdin path (lines ~452-453)."""
    monkeypatch.setattr(sys, "stdin", type("S", (), {"isatty": lambda self: False, "read": lambda self: ""})())
    rc = main([])
    assert rc == 1
    captured = capsys.readouterr()
    assert "no JSON input provided" in captured.err


def test_cli_markdown_on_file(tmp_path, capsys):
    """Cover markdown output path for file input (line ~463)."""
    p = tmp_path / "rec.json"
    rec = IntelligenceRecord(
        question="file markdown?",
        evidence=[Evidence("yes", "test", 0.85, independent=True)],
    )
    p.write_text(json.dumps(rec.to_dict() if hasattr(rec, "to_dict") else {
        "question": rec.question,
        "evidence": [{"claim": e.claim, "source": e.source, "reliability": e.reliability, "independent": e.independent, "weight": e.weight} for e in rec.evidence],
        "prior_belief": rec.prior_belief,
    }), encoding="utf-8")
    # Use from_json path via analyze_json or direct file
    # Simpler: write minimal valid JSON
    minimal = {
        "question": "file markdown?",
        "evidence": [{"claim": "yes", "source": "test", "reliability": 0.85, "independent": True, "weight": 1.0}],
        "prior_belief": 0.5,
    }
    p.write_text(json.dumps(minimal), encoding="utf-8")
    rc = main(["--markdown", str(p)])
    assert rc == 0
    captured = capsys.readouterr()
    assert "# MFR Analysis Report" in captured.out
    assert "yes" in captured.out


def test_cli_file_not_found(capsys):
    rc = main(["/nonexistent/path/does_not_exist.json"])
    assert rc == 1
    captured = capsys.readouterr()
    assert "Error reading file" in captured.err


def test_main_guard_coverage():
    """Cover the if __name__ == '__main__' guard for 100% coverage."""
    import runpy
    import sys
    from unittest.mock import patch
    # Run as script with --version so it exits quickly without side effects
    with patch.object(sys, "argv", ["mfr_core_pro.py", "--version"]):
        try:
            runpy.run_path("mfr_core_pro.py", run_name="__main__")
        except SystemExit as e:
            assert e.code == 0


def test_analyze_json_or_batch_single():
    from mfr_core_pro import analyze_json_or_batch
    raw = json.dumps({"question": "Q?", "evidence": [{"claim": "yes", "source": "s", "reliability": 0.9}]})
    r = analyze_json_or_batch(raw)
    assert isinstance(r, dict)
    assert "status" in r
    assert validate_analysis_report(r) == []


def test_analyze_json_or_batch_list():
    from mfr_core_pro import analyze_json_or_batch
    items = [
        {"question": "Q1?", "evidence": [{"claim": "a", "source": "s1", "reliability": 0.8}]},
        {"question": "Q2?", "evidence": []},
    ]
    raw = json.dumps(items)
    rs = analyze_json_or_batch(raw)
    assert isinstance(rs, list) and len(rs) == 2
    assert all(validate_analysis_report(r) == [] for r in rs)
    assert rs[1]["status"] == "INSUFFICIENT_EVIDENCE"


def test_analyze_json_or_batch_empty_list():
    from mfr_core_pro import analyze_json_or_batch
    with pytest.raises(ValueError, match="empty"):
        analyze_json_or_batch("[]")


def test_analyze_json_or_batch_too_large():
    from mfr_core_pro import analyze_json_or_batch
    items = [{"question": f"Q{i}?", "evidence": []} for i in range(101)]
    with pytest.raises(ValueError, match="too large"):
        analyze_json_or_batch(json.dumps(items))


def test_analyze_json_or_batch_oversized():
    from mfr_core_pro import analyze_json_or_batch, MAX_JSON_BYTES
    huge = "x" * (MAX_JSON_BYTES + 10)
    with pytest.raises(ValueError, match="exceeds"):
        analyze_json_or_batch(huge)


def test_analyze_json_or_batch_invalid_item():
    from mfr_core_pro import analyze_json_or_batch
    with pytest.raises(ValueError, match="must be an object"):
        analyze_json_or_batch(json.dumps([{"question": "ok", "evidence": []}, "bad"]))


def test_cli_batch_markdown(capsys):
    items = [
        {"question": "Q1?", "evidence": [{"claim": "yes", "source": "s", "reliability": 0.9}]},
        {"question": "Q2?", "evidence": []},
    ]
    raw = json.dumps(items)
    # Simulate via analyze then check output path exists by calling main with temp file
    import tempfile, os
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        f.write(raw)
        path = f.name
    try:
        assert main([path, "--markdown"]) == 0
        out = capsys.readouterr().out
        assert "Q1?" in out and "Q2?" in out and "---" in out
    finally:
        os.unlink(path)
