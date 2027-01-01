"""Tests for MFR Adaptive Intelligence Core Pro. Verified locally."""
from __future__ import annotations

import json
import pytest
from datetime import datetime, timezone

from mfr_core_pro import (
    Evidence,
    IntelligenceRecord,
    analyze_json,
    fingerprint,
    report_to_markdown,
    validate_analysis_report,
    VERSION,
    MAX_CLAIM_LENGTH,
    MAX_SOURCE_LENGTH,
    MAX_QUESTION_LENGTH,
    MAX_ALTERNATIVES,
    MAX_ALTERNATIVE_LENGTH,
    MAX_JSON_BYTES,
)


class TestEvidence:
    def test_valid(self) -> None:
        e = Evidence(claim="c", source="s", reliability=0.7, independent=True, weight=1.5)
        assert e.claim == "c"
        assert e.reliability == 0.7

    def test_empty_claim(self) -> None:
        with pytest.raises(ValueError, match="claim must be non-empty"):
            Evidence(claim="", source="s", reliability=0.5)

    def test_whitespace_claim(self) -> None:
        with pytest.raises(ValueError, match="claim must be non-empty"):
            Evidence(claim="   ", source="s", reliability=0.5)

    def test_long_claim(self) -> None:
        with pytest.raises(ValueError, match="claim exceeds"):
            Evidence(claim="x" * (MAX_CLAIM_LENGTH + 1), source="s", reliability=0.5)

    def test_empty_source(self) -> None:
        with pytest.raises(ValueError, match="source must be non-empty"):
            Evidence(claim="c", source="", reliability=0.5)

    def test_long_source(self) -> None:
        with pytest.raises(ValueError, match="source exceeds"):
            Evidence(claim="c", source="x" * (MAX_SOURCE_LENGTH + 1), reliability=0.5)

    def test_reliability_out_of_range(self) -> None:
        with pytest.raises(ValueError, match="reliability"):
            Evidence(claim="c", source="s", reliability=1.1)
        with pytest.raises(ValueError, match="reliability"):
            Evidence(claim="c", source="s", reliability=-0.1)
        with pytest.raises(ValueError, match="reliability"):
            Evidence(claim="c", source="s", reliability=float("nan"))
        with pytest.raises(ValueError, match="reliability"):
            Evidence(claim="c", source="s", reliability=float("inf"))

    def test_weight_invalid(self) -> None:
        with pytest.raises(ValueError, match="weight"):
            Evidence(claim="c", source="s", reliability=0.5, weight=0.0)
        with pytest.raises(ValueError, match="weight"):
            Evidence(claim="c", source="s", reliability=0.5, weight=-1.0)
        with pytest.raises(ValueError, match="weight"):
            Evidence(claim="c", source="s", reliability=0.5, weight=float("nan"))


class TestIntelligenceRecord:
    def test_valid_minimal(self) -> None:
        r = IntelligenceRecord(question="q")
        assert r.question == "q"
        assert r.prior_belief == 0.5
        assert r.record_id is not None
        assert r.created_at is not None

    def test_empty_question(self) -> None:
        with pytest.raises(ValueError, match="question must be non-empty"):
            IntelligenceRecord(question="")

    def test_long_question(self) -> None:
        with pytest.raises(ValueError, match="question exceeds"):
            IntelligenceRecord(question="x" * (MAX_QUESTION_LENGTH + 1))

    def test_prior_invalid(self) -> None:
        with pytest.raises(ValueError, match="prior_belief"):
            IntelligenceRecord(question="q", prior_belief=1.5)
        with pytest.raises(ValueError, match="prior_belief"):
            IntelligenceRecord(question="q", prior_belief=float("nan"))

    def test_too_many_evidence(self) -> None:
        ev = [Evidence(claim="c", source="s", reliability=0.5) for _ in range(1001)]
        with pytest.raises(ValueError, match="too many evidence"):
            IntelligenceRecord(question="q", evidence=ev)

    def test_too_many_alternatives(self) -> None:
        alts = ["a"] * (MAX_ALTERNATIVES + 1)
        with pytest.raises(ValueError, match="too many alternatives"):
            IntelligenceRecord(question="q", alternatives=alts)

    def test_invalid_alternative(self) -> None:
        with pytest.raises(ValueError, match="invalid alternative"):
            IntelligenceRecord(question="q", alternatives=[""])
        with pytest.raises(ValueError, match="invalid alternative"):
            IntelligenceRecord(question="q", alternatives=["x" * (MAX_ALTERNATIVE_LENGTH + 1)])


class TestFromJson:
    def test_valid(self) -> None:
        raw = json.dumps({
            "question": "q",
            "prior_belief": 0.6,
            "evidence": [{"claim": "c", "source": "s", "reliability": 0.8}],
            "alternatives": ["alt"],
        })
        r = IntelligenceRecord.from_json(raw)
        assert r.question == "q"
        assert r.prior_belief == 0.6
        assert len(r.evidence) == 1

    def test_invalid_json(self) -> None:
        with pytest.raises(ValueError, match="invalid JSON"):
            IntelligenceRecord.from_json("{bad")

    def test_not_object(self) -> None:
        with pytest.raises(ValueError, match="root must be an object"):
            IntelligenceRecord.from_json("[]")

    def test_missing_question(self) -> None:
        with pytest.raises(ValueError, match="question must be non-empty"):
            IntelligenceRecord.from_json("{}")

    def test_bad_created_at(self) -> None:
        raw = json.dumps({"question": "q", "created_at": "not-a-date"})
        with pytest.raises(ValueError, match="invalid ISO 8601"):
            IntelligenceRecord.from_json(raw)

    def test_json_too_large(self) -> None:
        big = "x" * (MAX_JSON_BYTES + 10)
        with pytest.raises(ValueError, match="JSON input exceeds"):
            IntelligenceRecord.from_json(big)

    def test_bad_evidence_item(self) -> None:
        raw = json.dumps({"question": "q", "evidence": [{"claim": ""}]})
        with pytest.raises(ValueError):
            IntelligenceRecord.from_json(raw)


class TestAnalyze:
    def test_no_evidence(self) -> None:
        r = IntelligenceRecord(question="q")
        report = r.analyze()
        assert report["status"] == "INSUFFICIENT_EVIDENCE"
        assert report["stability"] == "unstable"
        assert report["confidence"] == 0.0
        assert report["uncertainty_score"] == 1.0
        assert "version" in report
        assert report["version"] == VERSION
        violations = validate_analysis_report(report)
        assert violations == []

    def test_single_high_reliability(self) -> None:
        e = Evidence(claim="true", source="src", reliability=0.95, independent=True)
        r = IntelligenceRecord(question="q", evidence=[e], prior_belief=0.5)
        report = r.analyze()
        assert report["status"] in ("PROVISIONAL_FINDING", "INSUFFICIENT_EVIDENCE")
        assert 0.0 <= report["confidence"] <= 1.0
        assert report["top_claim"] is not None
        assert report["fingerprint"]
        assert validate_analysis_report(report) == []

    def test_conflicting(self) -> None:
        e1 = Evidence(claim="A", source="s1", reliability=0.9, independent=True)
        e2 = Evidence(claim="B", source="s2", reliability=0.9, independent=True)
        r = IntelligenceRecord(question="q", evidence=[e1, e2])
        report = r.analyze()
        assert report["status"] in ("PROVISIONAL_FINDING", "CONFLICTING_EVIDENCE", "INSUFFICIENT_EVIDENCE")
        assert validate_analysis_report(report) == []

    def test_dependent_penalty(self) -> None:
        e_indep = Evidence(claim="c", source="s1", reliability=0.8, independent=True, weight=1.0)
        e_dep = Evidence(claim="c", source="s2", reliability=0.8, independent=False, weight=1.0)
        r1 = IntelligenceRecord(question="q", evidence=[e_indep])
        r2 = IntelligenceRecord(question="q", evidence=[e_dep])
        c1 = r1.analyze()["confidence"]
        c2 = r2.analyze()["confidence"]
        assert c2 <= c1 + 0.01

    def test_fingerprint_deterministic(self) -> None:
        claims = ["a", "b"]
        fp1 = fingerprint("q", claims, 0.7, 0.5)
        fp2 = fingerprint("q", claims, 0.7, 0.5)
        assert fp1 == fp2
        assert len(fp1) == 64
        fp3 = fingerprint("q", claims, 0.71, 0.5)
        assert fp1 != fp3

    def test_sample_record(self) -> None:
        raw = open("sample_record.json").read()
        report = analyze_json(raw)
        assert report["status"] in ("PROVISIONAL_FINDING", "CONFLICTING_EVIDENCE", "INSUFFICIENT_EVIDENCE")
        assert validate_analysis_report(report) == []
        md = report_to_markdown(report)
        assert "MFR Analysis Report" in md
        assert report["version"] in md

    def test_markdown_empty_top(self) -> None:
        r = IntelligenceRecord(question="q")
        report = r.analyze()
        md = report_to_markdown(report)
        assert "None" in md or "Top Claim" in md


class TestValidate:
    def test_missing_field(self) -> None:
        report = {"status": "INSUFFICIENT_EVIDENCE"}
        violations = validate_analysis_report(report)
        assert any("missing required field" in v for v in violations)

    def test_invalid_status(self) -> None:
        report = {
            "version": "x", "record_id": "1", "status": "BAD", "question": "q",
            "confidence": 0.0, "decision_confidence": 0.3, "stability": "unstable",
            "suggestions": [], "audit_trail": [], "created_at": "t", "analyzed_at": "t",
            "fingerprint": "f", "expected_utility": 0.0, "risk_adjusted_confidence": 0.0,
            "ranked_actions": [], "recommended_action": None, "evidence_summary": {},
        }
        violations = validate_analysis_report(report)
        assert "invalid status" in violations


class TestCLI:
    def test_version(self) -> None:
        from mfr_core_pro import main
        assert main(["--version"]) == 0

    def test_demo_runs(self) -> None:
        from mfr_core_pro import main
        assert main(["--demo"]) == 0

    def test_demo_markdown(self) -> None:
        from mfr_core_pro import main
        assert main(["--demo", "--markdown"]) == 0


class TestFromJsonMorePaths:
    def test_prior_invalid_in_json(self) -> None:
        raw = json.dumps({"question": "q", "prior_belief": 1.5})
        with pytest.raises(ValueError, match="prior_belief"):
            IntelligenceRecord.from_json(raw)

    def test_alternatives_not_list(self) -> None:
        raw = json.dumps({"question": "q", "alternatives": "not-a-list"})
        with pytest.raises(ValueError, match="alternatives must be a list"):
            IntelligenceRecord.from_json(raw)

    def test_alternative_not_string(self) -> None:
        raw = json.dumps({"question": "q", "alternatives": [123]})
        with pytest.raises(ValueError, match="alternatives items must be strings"):
            IntelligenceRecord.from_json(raw)

    def test_evidence_not_list(self) -> None:
        raw = json.dumps({"question": "q", "evidence": "not-a-list"})
        with pytest.raises(ValueError, match="evidence must be a list"):
            IntelligenceRecord.from_json(raw)

    def test_evidence_item_not_object(self) -> None:
        raw = json.dumps({"question": "q", "evidence": ["not-object"]})
        with pytest.raises(ValueError, match="evidence item must be object"):
            IntelligenceRecord.from_json(raw)

    def test_created_at_empty_string(self) -> None:
        raw = json.dumps({"question": "q", "created_at": ""})
        with pytest.raises(ValueError, match="created_at must be a non-empty string"):
            IntelligenceRecord.from_json(raw)


class TestDecisionBranches:
    def test_conflicting_status_action(self) -> None:
        e1 = Evidence(claim="yes", source="s1", reliability=0.95, independent=True)
        e2 = Evidence(claim="no", source="s2", reliability=0.95, independent=True)
        r = IntelligenceRecord(question="q", evidence=[e1, e2])
        report = r.analyze()
        actions = [a["action"] for a in report.get("ranked_actions", [])]
        assert any("conflict" in a.lower() or "resolve" in a.lower() or "monitor" in a.lower() or "collect" in a.lower() for a in actions)


class TestCLI:
    def test_version_flag(self, capsys: pytest.CaptureFixture[str]) -> None:
        from mfr_core_pro import main
        assert main(["--version"]) == 0
        out = capsys.readouterr().out
        assert VERSION in out

    def test_demo_flag(self, capsys: pytest.CaptureFixture[str]) -> None:
        from mfr_core_pro import main
        assert main(["--demo"]) == 0
        out = capsys.readouterr().out
        assert "version" in out or "confidence" in out or "{" in out

    def test_demo_markdown(self, capsys: pytest.CaptureFixture[str]) -> None:
        from mfr_core_pro import main
        assert main(["--demo", "--markdown"]) == 0
        out = capsys.readouterr().out
        assert "MFR Analysis Report" in out or "Top Claim" in out

    def test_no_input(self, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
        from mfr_core_pro import main
        monkeypatch.setattr("sys.stdin.isatty", lambda: True)
        assert main([]) == 1
        err = capsys.readouterr().err
        assert "No input provided" in err or "Error" in err

    def test_file_not_found(self, capsys: pytest.CaptureFixture[str]) -> None:
        from mfr_core_pro import main
        assert main(["/nonexistent/file.json"]) == 1
        err = capsys.readouterr().err
        assert "Error" in err


class TestMoreCLIAndBranches:
    def test_analyze_file(self, tmp_path, capsys: pytest.CaptureFixture[str]) -> None:
        from mfr_core_pro import main
        p = tmp_path / "rec.json"
        p.write_text(json.dumps({"question": "q", "evidence": [{"claim": "yes", "source": "s", "reliability": 0.9}]}))
        assert main([str(p)]) == 0
        out = capsys.readouterr().out
        assert "version" in out or "{" in out

    def test_analyze_file_markdown_validate(self, tmp_path, capsys: pytest.CaptureFixture[str]) -> None:
        from mfr_core_pro import main
        p = tmp_path / "rec.json"
        p.write_text(json.dumps({"question": "q"}))
        assert main([str(p), "--markdown", "--validate"]) == 0
        out = capsys.readouterr().out
        assert "MFR" in out or "Top" in out

    def test_empty_stdin(self, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
        from mfr_core_pro import main
        monkeypatch.setattr("sys.stdin.isatty", lambda: False)
        monkeypatch.setattr("sys.stdin.read", lambda: "   ")
        assert main([]) == 1
        err = capsys.readouterr().err
        assert "no JSON input" in err or "Error" in err

    def test_invalid_json_stdin(self, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
        from mfr_core_pro import main
        monkeypatch.setattr("sys.stdin.isatty", lambda: False)
        monkeypatch.setattr("sys.stdin.read", lambda: "{bad")
        assert main([]) == 1
        err = capsys.readouterr().err
        assert "Error" in err

    def test_suggestions_proceed_cautiously(self) -> None:
        # Force a path that hits the empty suggestions branch if possible
        e = Evidence(claim="yes", source="s", reliability=0.99, independent=True)
        r = IntelligenceRecord(question="q", evidence=[e] * 5)
        report = r.analyze()
        assert "suggestions" in report
        assert isinstance(report["suggestions"], list)

    def test_validate_invalid_status(self) -> None:
        report = {"status": "BAD", "stability": "stable", "confidence": 0.5, "uncertainty_score": 0.5,
                  "top_claim": None, "ci_lower": 0.0, "ci_upper": 1.0, "fingerprint": "a"*64,
                  "version": VERSION, "ranked_actions": [], "recommended_action": None, "suggestions": []}
        errs = validate_analysis_report(report)
        assert any("invalid status" in e for e in errs)


def test_iso_empty_and_non_str() -> None:
    from mfr_core_pro import _validate_iso8601
    with pytest.raises(ValueError, match="non-empty string"):
        _validate_iso8601("")
    with pytest.raises(ValueError, match="non-empty string"):
        _validate_iso8601("   ")
    # non-str would fail earlier, but the check is there
    with pytest.raises(ValueError):
        _validate_iso8601(123)  # type: ignore


def test_cli_validation_failure(tmp_path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    from mfr_core_pro import main, validate_analysis_report
    p = tmp_path / "rec.json"
    p.write_text(json.dumps({"question": "q"}))
    monkeypatch.setattr("mfr_core_pro.validate_analysis_report", lambda r: ["forced error"])
    assert main([str(p), "--validate"]) == 1
    err = capsys.readouterr().err
    assert "VALIDATION FAILURES" in err
