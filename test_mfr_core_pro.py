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


class TestCLIFullPaths:
    def test_json_file_success(self, tmp_path):
        from mfr_core_pro import main
        data = {"question": "q?", "evidence": [{"claim": "yes", "source": "s", "reliability": 0.9}]}
        f = tmp_path / "rec.json"
        f.write_text(json.dumps(data))
        assert main([str(f)]) == 0

    def test_json_file_markdown_validate(self, tmp_path):
        from mfr_core_pro import main
        data = {"question": "q?", "evidence": [{"claim": "yes", "source": "s", "reliability": 0.9}]}
        f = tmp_path / "rec.json"
        f.write_text(json.dumps(data))
        assert main([str(f), "--markdown", "--validate"]) == 0

    def test_file_not_found(self):
        from mfr_core_pro import main
        assert main(["/nonexistent/file.json"]) == 1

    def test_stdin_success(self, monkeypatch):
        from mfr_core_pro import main
        data = json.dumps({"question": "q?", "evidence": [{"claim": "yes", "source": "s", "reliability": 0.8}]})
        monkeypatch.setattr("sys.stdin", type("S", (), {"isatty": lambda self: False, "read": lambda self: data})())
        assert main([]) == 0

    def test_stdin_empty(self, monkeypatch):
        from mfr_core_pro import main
        monkeypatch.setattr("sys.stdin", type("S", (), {"isatty": lambda self: False, "read": lambda self: "   "})())
        assert main([]) == 1

    def test_no_input_tty(self, monkeypatch):
        from mfr_core_pro import main
        monkeypatch.setattr("sys.stdin", type("S", (), {"isatty": lambda self: True, "read": lambda self: ""})())
        assert main([]) == 1

    def test_invalid_json_error(self, tmp_path):
        from mfr_core_pro import main
        f = tmp_path / "bad.json"
        f.write_text("{not json")
        assert main([str(f)]) == 1

    def test_demo_validate_ok(self):
        from mfr_core_pro import main
        assert main(["--demo", "--validate"]) == 0


class TestMoreEdges:
    def test_evidence_claim_too_long(self):
        with pytest.raises(ValueError):
            Evidence(claim="x" * 1001, source="s", reliability=0.5)

    def test_source_too_long(self):
        with pytest.raises(ValueError):
            Evidence(claim="c", source="s" * 300, reliability=0.5)

    def test_invalid_iso_created_at(self):
        raw = json.dumps({"question": "q", "created_at": "not-a-date"})
        with pytest.raises(ValueError):
            IntelligenceRecord.from_json(raw)

    def test_prior_out_of_range_from_json(self):
        raw = json.dumps({"question": "q", "prior_belief": 1.5})
        with pytest.raises(ValueError):
            IntelligenceRecord.from_json(raw)

    def test_alternatives_not_list(self):
        raw = json.dumps({"question": "q", "alternatives": "bad"})
        with pytest.raises(ValueError):
            IntelligenceRecord.from_json(raw)

    def test_evidence_not_list(self):
        raw = json.dumps({"question": "q", "evidence": "bad"})
        with pytest.raises(ValueError):
            IntelligenceRecord.from_json(raw)

    def test_validate_invalid_stability(self):
        report = {
            "version": "x", "record_id": "1", "status": "INSUFFICIENT_EVIDENCE", "question": "q",
            "confidence": 0.0, "decision_confidence": 0.3, "stability": "bad",
            "suggestions": [], "audit_trail": [], "created_at": "t", "analyzed_at": "t",
            "fingerprint": "f", "expected_utility": 0.0, "risk_adjusted_confidence": 0.0,
            "ranked_actions": [], "recommended_action": None, "evidence_summary": {},
        }
        violations = validate_analysis_report(report)
        assert "invalid stability" in violations

    def test_validate_bad_recommended_action(self):
        report = {
            "version": "x", "record_id": "1", "status": "INSUFFICIENT_EVIDENCE", "question": "q",
            "confidence": 0.0, "decision_confidence": 0.3, "stability": "unstable",
            "suggestions": [], "audit_trail": [], "created_at": "t", "analyzed_at": "t",
            "fingerprint": "f", "expected_utility": 0.0, "risk_adjusted_confidence": 0.0,
            "ranked_actions": [], "recommended_action": 123, "evidence_summary": {},
        }
        violations = validate_analysis_report(report)
        assert any("recommended_action" in v for v in violations)


class TestRemainingCoverage:
    def test_alternatives_item_not_str(self):
        raw = json.dumps({"question": "q", "alternatives": [123]})
        with pytest.raises(ValueError, match="alternatives items must be strings"):
            IntelligenceRecord.from_json(raw)

    def test_evidence_item_not_object(self):
        raw = json.dumps({"question": "q", "evidence": ["not-obj"]})
        with pytest.raises(ValueError, match="evidence item must be object"):
            IntelligenceRecord.from_json(raw)

    def test_created_at_not_string(self):
        raw = json.dumps({"question": "q", "created_at": 123})
        with pytest.raises(ValueError, match="created_at must be a non-empty string"):
            IntelligenceRecord.from_json(raw)

    def test_created_at_empty_string(self):
        raw = json.dumps({"question": "q", "created_at": "   "})
        with pytest.raises(ValueError, match="created_at must be a non-empty string"):
            IntelligenceRecord.from_json(raw)

    def test_high_independent_suggestion_branch(self):
        evid = [Evidence(claim="yes", source=f"s{i}", reliability=0.95, independent=True) for i in range(5)]
        r = IntelligenceRecord(question="q", evidence=evid, prior_belief=0.6)
        report = r.analyze()
        assert any("Continue monitoring" in s for s in report["suggestions"])

    def test_validate_failure_path_via_monkeypatch(self, monkeypatch, tmp_path):
        from mfr_core_pro import main, validate_analysis_report
        # Force validation to fail
        monkeypatch.setattr("mfr_core_pro.validate_analysis_report", lambda r: ["forced error"])
        data = {"question": "q?", "evidence": [{"claim": "yes", "source": "s", "reliability": 0.9}]}
        f = tmp_path / "rec.json"
        f.write_text(json.dumps(data))
        assert main([str(f), "--validate"]) == 1

    def test_demo_validate_failure_via_monkeypatch(self, monkeypatch):
        from mfr_core_pro import main
        monkeypatch.setattr("mfr_core_pro.validate_analysis_report", lambda r: ["forced demo error"])
        assert main(["--demo", "--validate"]) == 1

    def test_direct_iso_invalid_type(self):
        from mfr_core_pro import _validate_iso8601
        with pytest.raises(ValueError, match="non-empty string"):
            _validate_iso8601(123)  # type: ignore
        with pytest.raises(ValueError, match="non-empty string"):
            _validate_iso8601("")
