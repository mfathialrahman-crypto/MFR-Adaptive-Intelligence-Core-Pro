#!/usr/bin/env python3
"""MFR Adaptive Intelligence Core Pro — public transparent decision layer.

Evidence → Bayesian Beta update → verification → ranked actions.
Zero-dependency. Deterministic and auditable.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple, TypedDict

from version import VERSION

class RankedAction(TypedDict):
    action: str
    utility: float
    risk: float


PRIOR_STRENGTH = 2.0
MIN_DECISION_CONFIDENCE = 0.0
MAX_DECISION_CONFIDENCE = 1.0


def _validate_iso8601(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("created_at must be a string")
    try:
        if value.endswith("Z"):
            datetime.fromisoformat(value[:-1] + "+00:00")
        else:
            datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"created_at is not valid ISO-8601: {value}") from exc
    return value


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fingerprint(
    question: str,
    claims: Sequence[str],
    confidence: float,
    prior_belief: float = 0.5,
) -> str:
    payload = json.dumps(
        {
            "question": question,
            "claims": sorted(claims),
            "confidence": round(confidence, 6),
            "prior_belief": round(prior_belief, 6),
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


@dataclass
class Evidence:
    claim: str
    reliability: float
    independent: bool = True
    source: Optional[str] = None

    def __post_init__(self) -> None:
        if not isinstance(self.claim, str) or not self.claim.strip():
            raise ValueError("claim must be a non-empty string")
        if not 0.0 <= self.reliability <= 1.0:
            raise ValueError("reliability must be in [0, 1]")

    @property
    def effective_weight(self) -> float:
        # Independent evidence contributes full weight; dependent is discounted.
        return self.reliability if self.independent else self.reliability * 0.5


@dataclass
class IntelligenceRecord:
    question: str
    evidence: List[Evidence] = field(default_factory=list)
    prior_belief: float = 0.5
    record_id: Optional[str] = None
    created_at: Optional[str] = None

    def __post_init__(self) -> None:
        if not isinstance(self.question, str) or not self.question.strip():
            raise ValueError("question must be a non-empty string")
        if not 0.0 <= self.prior_belief <= 1.0:
            raise ValueError("prior_belief must be in [0, 1]")
        if self.created_at is not None:
            self.created_at = _validate_iso8601(self.created_at)
        else:
            self.created_at = _now_iso()
        if self.record_id is None:
            self.record_id = fingerprint(self.question, [e.claim for e in self.evidence], 0.0, self.prior_belief)[:12]

    @classmethod
    def from_json(cls, raw: str) -> "IntelligenceRecord":
        data = json.loads(raw)
        evidence = [
            Evidence(
                claim=item["claim"],
                reliability=float(item["reliability"]),
                independent=item.get("independent", True),
                source=item.get("source"),
            )
            for item in data.get("evidence", [])
        ]
        return cls(
            question=data["question"],
            evidence=evidence,
            prior_belief=float(data.get("prior_belief", 0.5)),
            record_id=data.get("record_id"),
            created_at=data.get("created_at"),
        )

    def analyze(self) -> Dict[str, Any]:
        analyzed_at = _now_iso()
        audit: List[Dict[str, Any]] = [
            {"event": "analysis_started", "at": analyzed_at, "prior_belief": self.prior_belief}
        ]

        # Group by claim
        claim_groups: Dict[str, List[Evidence]] = {}
        for ev in self.evidence:
            claim_groups.setdefault(ev.claim, []).append(ev)

        total = len(self.evidence)
        independent_count = sum(1 for e in self.evidence if e.independent)
        dependent_count = total - independent_count
        effective_independent_weight = sum(
            e.effective_weight for e in self.evidence if e.independent
        )

        evidence_summary = {
            "total": total,
            "independent": independent_count,
            "dependent": dependent_count,
            "effective_independent_weight": round(effective_independent_weight, 6),
        }

        if total == 0:
            status = "INSUFFICIENT_EVIDENCE"
            confidence = 0.0
            decision_confidence = 0.0
            stability = "unstable"
            expected_utility = 0.0
            risk_adjusted_confidence = 0.0
            ranked_actions: List[Dict[str, Any]] = [
                {"action": "Collect more evidence", "utility": 0.0, "risk": 1.0}
            ]
            recommended_action: Optional[str] = "Collect more evidence"
            suggestions = ["Collect more evidence before deciding."]
            top_claim = None
            competing_claims: List[Dict[str, Any]] = []
            conclusion = None
        else:
            # Compute posterior mean per claim
            claim_stats: List[Tuple[str, float, float, float]] = []  # claim, mean, alpha, beta
            for claim, evs in claim_groups.items():
                alpha = self.prior_belief * PRIOR_STRENGTH
                beta = (1.0 - self.prior_belief) * PRIOR_STRENGTH
                for ev in evs:
                    ew = ev.effective_weight
                    # Single conjugate update: success mass = ew * reliability, failure = ew * (1-rel)
                    alpha += ew * ev.reliability
                    beta += ew * (1.0 - ev.reliability)
                mean = alpha / (alpha + beta) if (alpha + beta) > 0 else 0.5
                claim_stats.append((claim, mean, alpha, beta))

            claim_stats.sort(key=lambda x: x[1], reverse=True)
            top_claim_name, top_mean, top_alpha, top_beta = claim_stats[0]
            # Approximate 95% CI width for Beta (rough)
            total_ab = top_alpha + top_beta
            if total_ab > 1:
                var = (top_alpha * top_beta) / (total_ab ** 2 * (total_ab + 1))
                ci_width = 1.96 * math.sqrt(max(var, 0.0)) * 2  # full width
            else:
                ci_width = 1.0
            ci_width = max(0.0, min(1.0, ci_width))

            confidence = top_mean
            risk_adjusted_confidence = max(0.0, confidence * (1.0 - 0.5 * ci_width))
            decision_confidence = max(
                MIN_DECISION_CONFIDENCE, min(MAX_DECISION_CONFIDENCE, risk_adjusted_confidence)
            )
            expected_utility = decision_confidence * 0.8  # simple utility model

            audit.append(
                {
                    "event": "posterior_computed",
                    "top_claim": top_claim_name,
                    "mean": round(top_mean, 6),
                    "ci_width": round(ci_width, 6),
                }
            )

            if total < 2 or confidence < 0.55:
                status = "INSUFFICIENT_EVIDENCE"
                stability = "unstable"
            else:
                # Check conflict: second claim close to first
                if len(claim_stats) > 1:
                    second_mean = claim_stats[1][1]
                    if abs(top_mean - second_mean) < 0.15 and second_mean > 0.4:
                        status = "CONFLICTING_EVIDENCE"
                        stability = "provisional"
                    else:
                        status = "PROVISIONAL_FINDING"
                        stability = "stable" if confidence > 0.75 else "provisional"
                else:
                    status = "PROVISIONAL_FINDING"
                    stability = "stable" if confidence > 0.75 else "provisional"

            # Ranked actions
            ranked_actions = []
            if status == "PROVISIONAL_FINDING" and stability == "stable":
                ranked_actions.append(
                    {"action": "Proceed with monitoring", "utility": expected_utility, "risk": 1.0 - decision_confidence}
                )
            if total >= 5 and decision_confidence > 0.7:
                ranked_actions.append(
                    {"action": "Continue monitoring", "utility": expected_utility * 0.9, "risk": 0.2}
                )
            ranked_actions.append(
                {"action": "Collect more evidence", "utility": 0.3, "risk": 0.6}
            )
            # Sort by utility descending
            ranked_actions.sort(key=lambda a: a["utility"], reverse=True)
            recommended_action = str(ranked_actions[0]["action"]) if ranked_actions else None

            suggestions = []
            if any("Continue monitoring" in str(a.get("action", "")) for a in ranked_actions):
                suggestions.append("Continue monitoring the current signals.")
            if status == "CONFLICTING_EVIDENCE":
                suggestions.append("Resolve conflicting claims with additional independent sources.")
            if status == "INSUFFICIENT_EVIDENCE":
                suggestions.append("Collect more evidence before deciding.")
            if not suggestions:
                suggestions.append("Review the top claim and audit trail.")

            top_claim = {
                "claim": top_claim_name,
                "posterior_mean": round(top_mean, 6),
                "alpha": round(top_alpha, 6),
                "beta": round(top_beta, 6),
                "ci_width": round(ci_width, 6),
            }
            competing_claims = [
                {"claim": c, "posterior_mean": round(m, 6)} for c, m, _, _ in claim_stats[1:4]
            ]
            conclusion = top_claim_name if status == "PROVISIONAL_FINDING" else None

        claims_for_fp = [e.claim for e in self.evidence]
        fp = fingerprint(self.question, claims_for_fp, confidence, prior_belief=self.prior_belief)

        report: Dict[str, Any] = {
            "version": VERSION,
            "record_id": self.record_id,
            "status": status,
            "question": self.question,
            "prior_belief": self.prior_belief,
            "confidence": round(confidence, 6),
            "decision_confidence": round(decision_confidence, 6),
            "stability": stability,
            "suggestions": suggestions,
            "audit_trail": audit,
            "created_at": self.created_at,
            "analyzed_at": analyzed_at,
            "fingerprint": fp,
            "expected_utility": round(expected_utility, 6),
            "risk_adjusted_confidence": round(risk_adjusted_confidence, 6),
            "ranked_actions": ranked_actions,
            "recommended_action": recommended_action,
            "top_claim": top_claim,
            "competing_claims": competing_claims,
            "conclusion": conclusion,
            "evidence_summary": evidence_summary,
        }
        audit.append({"event": "analysis_completed", "status": status, "fingerprint": fp})
        report["audit_trail"] = audit
        return report


def validate_analysis_report(report: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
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
        "fingerprint",
        "evidence_summary",
    ]
    for key in required:
        if key not in report:
            errors.append(f"missing required field: {key}")
    if report.get("status") not in (
        "INSUFFICIENT_EVIDENCE",
        "PROVISIONAL_FINDING",
        "CONFLICTING_EVIDENCE",
    ):
        errors.append("invalid status")
    return errors


def analyze_json(raw: str) -> Dict[str, Any]:
    record = IntelligenceRecord.from_json(raw)
    return record.analyze()


def report_to_markdown(report: Dict[str, Any]) -> str:
    lines = [
        f"# Analysis Report ({report.get('version', 'unknown')})",
        f"**Question:** {report.get('question', '')}",
        f"**Status:** {report.get('status', '')}",
        f"**Confidence:** {report.get('confidence', 0.0)}",
        f"**Decision confidence:** {report.get('decision_confidence', 0.0)}",
        f"**Prior belief:** {report.get('prior_belief', 0.5)}",
        f"**Fingerprint:** `{report.get('fingerprint', '')}`",
        "",
        "## Suggestions",
    ]
    for s in report.get("suggestions", []):
        lines.append(f"- {s}")
    lines.append("")
    lines.append("## Evidence Summary")
    es = report.get("evidence_summary", {})
    lines.append(f"- Total: {es.get('total', 0)}")
    lines.append(f"- Independent: {es.get('independent', 0)}")
    lines.append(f"- Dependent: {es.get('dependent', 0)}")
    return "\n".join(lines) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="MFR Adaptive Intelligence Core Pro")
    parser.add_argument("--version", action="store_true", help="Print version")
    parser.add_argument("--demo", action="store_true", help="Run built-in demo")
    parser.add_argument("--markdown", action="store_true", help="Output markdown report")
    parser.add_argument("--validate", action="store_true", help="Validate report against schema")
    parser.add_argument("file", nargs="?", help="JSON record file to analyze")
    args = parser.parse_args(argv)

    if args.version:
        print(VERSION)
        return 0

    if args.demo:
        demo_record = IntelligenceRecord(
            question="Is the system healthy?",
            evidence=[
                Evidence(claim="healthy", reliability=0.85, independent=True, source="metrics"),
                Evidence(claim="healthy", reliability=0.9, independent=True, source="logs"),
                Evidence(claim="degraded", reliability=0.3, independent=False, source="alert"),
            ],
            prior_belief=0.6,
        )
        report = demo_record.analyze()
        if args.markdown:
            print(report_to_markdown(report))
        else:
            print(json.dumps(report, indent=2))
        return 0

    if args.file:
        with open(args.file, encoding="utf-8") as f:
            raw = f.read()
        report = analyze_json(raw)
        if args.validate:
            errors = validate_analysis_report(report)
            if errors:
                print("Validation errors:", file=sys.stderr)
                for e in errors:
                    print(f"  - {e}", file=sys.stderr)
                return 1
        if args.markdown:
            print(report_to_markdown(report))
        else:
            print(json.dumps(report, indent=2))
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
