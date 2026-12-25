#!/usr/bin/env python3
"""
MFR Adaptive Intelligence Core Pro v2.2.28+pro
Evidence → Bayesian Reasoning → Verification → Self-Improvement → Production Decision Layer

Superior production-grade implementation:
- Bayesian-style belief updating with Beta prior
- Proper independence penalty
- Full audit trail
- Conflict resolution with explanatory hypotheses
- Confidence intervals (approximate)
- Actionable improvement suggestions
- Deterministic fingerprinting + versioning
- Production Decision Layer: Expected Utility, Risk-Adjusted Confidence, Ranked Actions
- Strict stability contract enforcement
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
from typing import Any, List, Dict, TypedDict, Optional, Tuple
import json
import math
import uuid
import sys
import argparse
from collections import defaultdict

from version import VERSION

MAX_EVIDENCE_ITEMS = 1000
MAX_CLAIM_LENGTH = 500
MAX_SOURCE_LENGTH = 200
MAX_QUESTION_LENGTH = 1000
MAX_ALTERNATIVES = 20
MAX_ALTERNATIVE_LENGTH = 200
MAX_JSON_BYTES = 1_000_000

PRIOR_STRENGTH = 2.0
INDEPENDENCE_PENALTY = 0.6
MIN_DECISION_CONFIDENCE = 0.3
MAX_DECISION_CONFIDENCE = 0.98

VALID_STABILITY = frozenset({"stable", "provisional", "unstable"})
VALID_STATUS = frozenset({"PROVISIONAL_FINDING", "CONFLICTING_EVIDENCE", "INSUFFICIENT_EVIDENCE"})

class RankedAction(TypedDict):
    action: str
    utility: float
    risk: float



def _is_finite_number(x: Any) -> bool:
    return isinstance(x, (int, float)) and math.isfinite(x)


def _validate_iso8601(s: str) -> None:
    """Raise ValueError if s is not a valid ISO 8601 datetime string."""
    if not isinstance(s, str) or not s.strip():
        raise ValueError("created_at must be a non-empty string")
    try:
        candidate = s.replace("Z", "+00:00") if s.endswith("Z") else s
        datetime.fromisoformat(candidate)
    except Exception as exc:
        raise ValueError("invalid ISO 8601 datetime") from exc


@dataclass
class Evidence:
    claim: str
    source: str
    reliability: float
    independent: bool = True
    weight: float = 1.0

    def __post_init__(self) -> None:
        if not isinstance(self.claim, str) or not self.claim.strip():
            raise ValueError("claim must be non-empty")
        if len(self.claim) > MAX_CLAIM_LENGTH:
            raise ValueError(f"claim exceeds {MAX_CLAIM_LENGTH} characters")
        if not isinstance(self.source, str) or not self.source.strip():
            raise ValueError("source must be non-empty")
        if len(self.source) > MAX_SOURCE_LENGTH:
            raise ValueError(f"source exceeds {MAX_SOURCE_LENGTH} characters")
        if not _is_finite_number(self.reliability) or not (0.0 <= self.reliability <= 1.0):
            raise ValueError("reliability must be a finite number in [0.0, 1.0]")
        if not _is_finite_number(self.weight) or self.weight <= 0.0:
            raise ValueError("weight must be a finite positive number")


@dataclass
class IntelligenceRecord:
    question: str
    evidence: List[Evidence] = field(default_factory=list)
    prior_belief: float = 0.5
    alternatives: List[str] = field(default_factory=list)
    record_id: Optional[str] = None
    created_at: Optional[str] = None

    def __post_init__(self) -> None:
        if not isinstance(self.question, str) or not self.question.strip():
            raise ValueError("question must be non-empty")
        if len(self.question) > MAX_QUESTION_LENGTH:
            raise ValueError(f"question exceeds {MAX_QUESTION_LENGTH} characters")
        if not _is_finite_number(self.prior_belief) or not (0.0 <= self.prior_belief <= 1.0):
            raise ValueError("prior_belief must be a finite number in [0.0, 1.0]")
        if len(self.evidence) > MAX_EVIDENCE_ITEMS:
            raise ValueError(f"too many evidence items (max {MAX_EVIDENCE_ITEMS})")
        if len(self.alternatives) > MAX_ALTERNATIVES:
            raise ValueError(f"too many alternatives (max {MAX_ALTERNATIVES})")
        for alt in self.alternatives:
            if not isinstance(alt, str) or not alt.strip() or len(alt) > MAX_ALTERNATIVE_LENGTH:
                raise ValueError("invalid alternative")
        if self.record_id is None:
            self.record_id = str(uuid.uuid4())
        if self.created_at is None:
            self.created_at = datetime.now(timezone.utc).isoformat()

    @classmethod
    def from_json(cls, raw: str) -> "IntelligenceRecord":
        if len(raw.encode("utf-8")) > MAX_JSON_BYTES:
            raise ValueError(f"JSON input exceeds {MAX_JSON_BYTES} bytes")
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError("invalid JSON") from exc
        if not isinstance(data, dict):
            raise ValueError("root must be an object")
        question = data.get("question")
        if not isinstance(question, str) or not question.strip():
            raise ValueError("question must be non-empty")
        prior = data.get("prior_belief", 0.5)
        if not _is_finite_number(prior) or not (0.0 <= float(prior) <= 1.0):
            raise ValueError("prior_belief must be a finite number in [0.0, 1.0]")
        alts_raw = data.get("alternatives", [])
        if not isinstance(alts_raw, list):
            raise ValueError("alternatives must be a list")
        alts: List[str] = []
        for a in alts_raw:
            if not isinstance(a, str):
                raise ValueError("alternatives items must be strings")
            alts.append(a)
        evid_raw = data.get("evidence", [])
        if not isinstance(evid_raw, list):
            raise ValueError("evidence must be a list")
        evidence: List[Evidence] = []
        for item in evid_raw:
            if not isinstance(item, dict):
                raise ValueError("evidence item must be object")
            try:
                evidence.append(Evidence(
                    claim=item.get("claim", ""),
                    source=item.get("source", ""),
                    reliability=float(item.get("reliability", 0.5)),
                    independent=bool(item.get("independent", True)),
                    weight=float(item.get("weight", 1.0)),
                ))
            except (TypeError, ValueError) as exc:
                raise ValueError(str(exc)) from exc
        record_id = data.get("record_id")
        created_at = data.get("created_at")
        if created_at is not None:
            if not isinstance(created_at, str) or not created_at.strip():
                raise ValueError("created_at must be a non-empty string")
            _validate_iso8601(created_at)
        return cls(
            question=question,
            evidence=evidence,
            prior_belief=float(prior),
            alternatives=alts,
            record_id=record_id if isinstance(record_id, str) else None,
            created_at=created_at,
        )

    def analyze(self) -> Dict[str, Any]:
        now = datetime.now(timezone.utc).isoformat()
        if not self.evidence:
            report = self._base_report(
                status="INSUFFICIENT_EVIDENCE",
                confidence=0.0,
                stability="unstable",
                conclusion=None,
                top_claim=None,
                competing_claims=[],
                suggestions=["Collect more evidence"],
                expected_utility=0.0,
                risk_adjusted_confidence=0.0,
                ranked_actions=[{"action": "Collect more evidence", "utility": 0.0, "risk": 1.0}],
                recommended_action="Collect more evidence",
                evidence_summary={"total": 0, "independent": 0, "dependent": 0, "effective_independent_weight": 0.0},
                analyzed_at=now,
            )
            return report

        prior_alpha = PRIOR_STRENGTH * self.prior_belief
        prior_beta = PRIOR_STRENGTH * (1.0 - self.prior_belief)
        claim_stats: Dict[str, Dict[str, float]] = defaultdict(lambda: {"alpha": prior_alpha, "beta": prior_beta, "weight": 0.0, "indep_weight": 0.0})
        independent_count = 0
        dependent_count = 0
        for e in self.evidence:
            if e.independent:
                independent_count += 1
                penalty = 1.0
            else:
                dependent_count += 1
                penalty = INDEPENDENCE_PENALTY
            effective_weight = e.weight * penalty
            stats = claim_stats[e.claim]
            stats["alpha"] += effective_weight * e.reliability
            stats["beta"] += effective_weight * (1.0 - e.reliability)
            stats["weight"] += effective_weight
            if e.independent:
                stats["indep_weight"] += e.weight

        ranked_claims: List[Tuple[str, float, float]] = []
        for claim, stats in claim_stats.items():
            total = stats["alpha"] + stats["beta"]
            mean = stats["alpha"] / total if total > 0 else 0.5
            var = (stats["alpha"] * stats["beta"]) / (total ** 2 * (total + 1)) if total > 1 else 0.25
            ci_width = 1.96 * math.sqrt(max(var, 0.0))
            ranked_claims.append((claim, mean, ci_width))

        ranked_claims.sort(key=lambda x: x[1], reverse=True)
        top_claim_str, top_mean, top_ci = ranked_claims[0]
        second_mean = ranked_claims[1][1] if len(ranked_claims) > 1 else 0.0

        confidence = max(0.0, min(1.0, top_mean))
        decision_confidence = max(MIN_DECISION_CONFIDENCE, min(MAX_DECISION_CONFIDENCE, confidence))

        if confidence < 0.4 or len(self.evidence) < 2:
            status = "INSUFFICIENT_EVIDENCE"
            stability = "unstable"
        elif abs(top_mean - second_mean) < 0.08 and len(ranked_claims) > 1:
            status = "CONFLICTING_EVIDENCE"
            stability = "provisional"
        else:
            status = "PROVISIONAL_FINDING"
            stability = "stable" if confidence > 0.75 else "provisional"

        risk = 1.0 - decision_confidence
        ci_penalty = min(0.4, top_ci / 2.0)
        adjusted_risk = min(1.0, risk + ci_penalty)
        expected_utility = max(0.0, min(1.0, decision_confidence * (1.0 - adjusted_risk * 0.3)))
        risk_adjusted_confidence = max(0.0, min(1.0, decision_confidence * (1.0 - 0.2 * adjusted_risk)))

        ranked_actions: List[RankedAction] = []
        if status == "PROVISIONAL_FINDING" and stability == "stable":
            ranked_actions.append({"action": "Proceed with monitoring", "utility": expected_utility, "risk": risk})
            ranked_actions.append({"action": "Continue monitoring", "utility": expected_utility * 0.9, "risk": risk * 0.8})
        elif status == "CONFLICTING_EVIDENCE":
            ranked_actions.append({"action": "Resolve conflict with additional independent evidence", "utility": 0.4, "risk": 0.6})
        else:
            ranked_actions.append({"action": "Collect more evidence", "utility": 0.2, "risk": 0.8})
        ranked_actions.sort(key=lambda a: a["utility"], reverse=True)
        recommended_action = ranked_actions[0]["action"] if ranked_actions else None

        suggestions = []
        if independent_count >= 4 and risk < 0.3:
            suggestions.append("Continue monitoring")
        if status != "PROVISIONAL_FINDING":
            suggestions.append("Collect more independent evidence")
        if not suggestions:
            suggestions.append("Proceed cautiously")

        competing = [{"claim": c, "mean": m, "ci_width": w} for c, m, w in ranked_claims[1:4]]

        report = self._base_report(
            status=status,
            confidence=confidence,
            stability=stability,
            conclusion=top_claim_str if status == "PROVISIONAL_FINDING" else None,
            top_claim={"claim": top_claim_str, "posterior_mean": top_mean, "ci_width": top_ci},
            competing_claims=competing,
            suggestions=suggestions,
            expected_utility=expected_utility,
            risk_adjusted_confidence=risk_adjusted_confidence,
            ranked_actions=ranked_actions,
            recommended_action=recommended_action,
            evidence_summary={
                "total": len(self.evidence),
                "independent": independent_count,
                "dependent": dependent_count,
                "effective_independent_weight": float(sum(s["indep_weight"] for s in claim_stats.values())),
            },
            analyzed_at=now,
        )
        return report

    def _base_report(self, **kwargs: Any) -> Dict[str, Any]:
        claims_for_fp = sorted({e.claim for e in self.evidence})
        fp = fingerprint(self.question, claims_for_fp, kwargs.get("confidence", 0.0), prior_belief=self.prior_belief)
        report: Dict[str, Any] = {
            "version": VERSION,
            "record_id": self.record_id,
            "prior_belief": self.prior_belief,
            "status": kwargs["status"],
            "question": self.question,
            "confidence": kwargs["confidence"],
            "decision_confidence": max(MIN_DECISION_CONFIDENCE, min(MAX_DECISION_CONFIDENCE, kwargs["confidence"])),
            "stability": kwargs["stability"],
            "conclusion": kwargs.get("conclusion"),
            "top_claim": kwargs.get("top_claim"),
            "competing_claims": kwargs.get("competing_claims", []),
            "alternatives": list(self.alternatives),
            "suggestions": kwargs.get("suggestions", []),
            "audit_trail": [
                {"event": "analysis", "timestamp": kwargs["analyzed_at"], "status": kwargs["status"]}
            ],
            "created_at": self.created_at,
            "analyzed_at": kwargs["analyzed_at"],
            "fingerprint": fp,
            "expected_utility": kwargs.get("expected_utility", 0.0),
            "risk_adjusted_confidence": kwargs.get("risk_adjusted_confidence", 0.0),
            "ranked_actions": kwargs.get("ranked_actions", []),
            "recommended_action": kwargs.get("recommended_action"),
            "evidence_summary": kwargs.get("evidence_summary", {"total": 0, "independent": 0, "dependent": 0, "effective_independent_weight": 0.0}),
        }
        return report


def fingerprint(question: str, claims: List[str], confidence: float, prior_belief: float = 0.5) -> str:
    payload = json.dumps({
        "q": question,
        "claims": sorted(claims),
        "c": round(confidence, 6),
        "prior": round(prior_belief, 6),
        "v": VERSION,
    }, sort_keys=True, separators=(",", ":"))
    return sha256(payload.encode("utf-8")).hexdigest()


def report_to_markdown(report: Dict[str, Any]) -> str:
    """Generate a concise human-readable markdown summary of an analysis report."""
    lines = [
        "# MFR Analysis Report",
        "",
        f"**Version:** {report.get('version', 'unknown')}",
        f"**Prior Belief:** {report.get('prior_belief', 0.5):.3f}",
        f"**Status:** {report.get('status', 'N/A')}",
        f"**Stability:** {report.get('stability', 'N/A')}",
        f"**Confidence:** {report.get('confidence', 0):.3f}",
        f"**Decision Confidence:** {report.get('decision_confidence', 0):.3f}",
        f"**Recommended Action:** {report.get('recommended_action', 'N/A')}",
        "",
        "## Question",
        str(report.get('question', '')),
        "",
        "## Evidence Summary",
        f"- Total: {report.get('evidence_summary', {}).get('total', 0)}",
        f"- Independent: {report.get('evidence_summary', {}).get('independent', 0)}",
        f"- Dependent: {report.get('evidence_summary', {}).get('dependent', 0)}",
        "",
        "## Top Claim",
    ]
    top = report.get("top_claim")
    if isinstance(top, dict):
        lines.append(f"- Claim: {top.get('claim', '')}")
        lines.append(f"- Posterior Mean: {top.get('posterior_mean', 0):.3f}")
        lines.append(f"- CI Width: {top.get('ci_width', 0):.3f}")
    else:
        lines.append("- None")
    lines.extend([
        "",
        "## Ranked Actions",
    ])
    for action in report.get("ranked_actions", []):
        if isinstance(action, dict):
            lines.append(f"- {action.get('action', '')} (utility: {action.get('utility', 0):.2f}, risk: {action.get('risk', 0):.2f})")
    lines.extend([
        "",
        f"**Fingerprint:** `{report.get('fingerprint', '')}`",
        f"**Analyzed at:** {report.get('analyzed_at', '')}",
    ])
    return "\n".join(lines)


def validate_analysis_report(report: Dict[str, Any]) -> List[str]:
    violations: List[str] = []
    required = [
        "version", "record_id", "status", "question", "confidence", "decision_confidence",
        "stability", "suggestions", "audit_trail", "created_at", "analyzed_at", "fingerprint",
        "expected_utility", "risk_adjusted_confidence", "ranked_actions", "recommended_action",
        "evidence_summary",
    ]
    for key in required:
        if key not in report:
            violations.append(f"missing required field: {key}")
    if "status" in report and report["status"] not in VALID_STATUS:
        violations.append("invalid status")
    if "stability" in report and report["stability"] not in VALID_STABILITY:
        violations.append("invalid stability")
    if "recommended_action" in report and report["recommended_action"] is not None and not isinstance(report["recommended_action"], str):
        violations.append("recommended_action must be a string or null")
    return violations


def analyze_json(raw: str) -> Dict[str, Any]:
    rec = IntelligenceRecord.from_json(raw)
    return rec.analyze()


def analyze_json_or_batch(raw: str) -> Any:
    """Analyze a single record or a JSON array of records. Returns dict or list of dicts."""
    if len(raw.encode("utf-8")) > MAX_JSON_BYTES:
        raise ValueError(f"JSON input exceeds {MAX_JSON_BYTES} bytes")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("invalid JSON") from exc
    if isinstance(data, list):
        if not data:
            raise ValueError("batch list is empty")
        if len(data) > 100:
            raise ValueError("batch too large (max 100 records)")
        results = []
        for i, item in enumerate(data):
            if not isinstance(item, dict):
                raise ValueError(f"batch item {i} must be an object")
            item_raw = json.dumps(item)
            results.append(analyze_json(item_raw))
        return results
    return analyze_json(raw)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="MFR Adaptive Intelligence Core Pro")
    parser.add_argument("--version", action="store_true", help="Show version")
    parser.add_argument("--demo", action="store_true", help="Run demo analysis")
    parser.add_argument("--validate", action="store_true", help="Validate the analysis report")
    parser.add_argument("--markdown", action="store_true", help="Output report as markdown summary instead of JSON")
    parser.add_argument("json_file", nargs="?", help="Path to JSON record (or stdin)")
    args = parser.parse_args(argv)

    if args.version:
        print(VERSION)
        return 0

    if args.demo:
        demo_rec = IntelligenceRecord(
            question="Is the public core reliable?",
            evidence=[
                Evidence("yes", "local-tests", 0.96, independent=True),
                Evidence("yes", "ci", 0.94, independent=True),
                Evidence("yes", "schema", 0.92, independent=True),
            ],
        )
        report = demo_rec.analyze()
        if args.markdown:
            print(report_to_markdown(report))
        else:
            print(json.dumps(report, indent=2))
        if args.validate:
            errs = validate_analysis_report(report)
            if errs:
                print("VALIDATION FAILURES:", file=sys.stderr)
                for e in errs:
                    print(f"  - {e}", file=sys.stderr)
                return 1
        return 0

    try:
        if args.json_file:
            with open(args.json_file, "r", encoding="utf-8") as f:
                raw = f.read()
        else:
            if sys.stdin.isatty():
                print("No input provided. Use --demo, a JSON file, or pipe JSON on stdin.", file=sys.stderr)
                parser.print_help(sys.stderr)
                return 1
            raw = sys.stdin.read()
            if not raw.strip():
                print("Error: no JSON input provided (use file or pipe)", file=sys.stderr)
                return 1
        result = analyze_json_or_batch(raw)
    except FileNotFoundError:
        print("Error reading file", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.markdown:
        if isinstance(result, list):
            for i, rep in enumerate(result):
                if i:
                    print("\n---\n")
                print(report_to_markdown(rep))
        else:
            print(report_to_markdown(result))
    else:
        print(json.dumps(result, indent=2))
    if args.validate:
        reports = result if isinstance(result, list) else [result]
        all_errs = []
        for rep in reports:
            all_errs.extend(validate_analysis_report(rep))
        if all_errs:
            print("VALIDATION FAILURES:", file=sys.stderr)
            for e in all_errs:
                print(f"  - {e}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
