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
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

from version import VERSION

# Limits (public contract)
MAX_CLAIM_LENGTH = 512
MAX_SOURCE_LENGTH = 256
MAX_QUESTION_LENGTH = 1024
MAX_EVIDENCE_ITEMS = 100
MAX_ALTERNATIVES = 20
MAX_ALTERNATIVE_LENGTH = 256
MAX_JSON_BYTES = 1_000_000

PRIOR_STRENGTH = 2.0  # alpha + beta for the prior
MIN_DECISION_CONFIDENCE = 0.0
MAX_DECISION_CONFIDENCE = 1.0
DEPENDENT_WEIGHT_PENALTY = 0.5  # dependent evidence contributes half weight


def _validate_iso8601(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("created_at must be a non-empty string")
    cleaned = value.strip()
    try:
        # Accept Z suffix
        datetime.fromisoformat(cleaned.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"invalid ISO 8601 datetime: {cleaned}") from exc
    return cleaned


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")


def fingerprint(
    question: str,
    claims: Sequence[str],
    confidence: float,
    prior_belief: Optional[float] = None,
) -> str:
    """Deterministic 64-char hex fingerprint. Claims sorted. Prior rounded to 6 decimals."""
    sorted_claims = sorted(str(c) for c in claims)
    prior_part = f"{float(prior_belief):.6f}" if prior_belief is not None else "none"
    payload = json.dumps(
        {
            "q": question,
            "claims": sorted_claims,
            "conf": round(float(confidence), 6),
            "prior": prior_part,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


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
        try:
            rel = float(self.reliability)
        except (TypeError, ValueError):
            raise ValueError("reliability must be a finite number in [0, 1]")
        if not math.isfinite(rel) or not (0.0 <= rel <= 1.0):
            raise ValueError("reliability must be a finite number in [0, 1]")
        self.reliability = rel
        try:
            w = float(self.weight)
        except (TypeError, ValueError):
            raise ValueError("weight must be a positive finite number")
        if not math.isfinite(w) or w <= 0.0:
            raise ValueError("weight must be a positive finite number")
        self.weight = w
        self.independent = bool(self.independent)
        self.claim = self.claim.strip()
        self.source = self.source.strip()

    @property
    def effective_weight(self) -> float:
        base = self.weight
        if not self.independent:
            base *= DEPENDENT_WEIGHT_PENALTY
        return base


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
        self.question = self.question.strip()
        try:
            p = float(self.prior_belief)
        except (TypeError, ValueError):
            raise ValueError("prior_belief must be a finite number in [0, 1]")
        if not math.isfinite(p) or not (0.0 <= p <= 1.0):
            raise ValueError("prior_belief must be a finite number in [0, 1]")
        self.prior_belief = p
        if len(self.evidence) > MAX_EVIDENCE_ITEMS:
            raise ValueError(f"too many evidence items (max {MAX_EVIDENCE_ITEMS})")
        if len(self.alternatives) > MAX_ALTERNATIVES:
            raise ValueError(f"too many alternatives (max {MAX_ALTERNATIVES})")
        cleaned_alts: List[str] = []
        for alt in self.alternatives:
            if not isinstance(alt, str) or not alt.strip():
                raise ValueError("invalid alternative")
            if len(alt) > MAX_ALTERNATIVE_LENGTH:
                raise ValueError("invalid alternative")
            cleaned_alts.append(alt.strip())
        self.alternatives = cleaned_alts
        if self.record_id is None:
            self.record_id = str(uuid.uuid4())
        if self.created_at is None:
            self.created_at = _now_iso()
        else:
            self.created_at = _validate_iso8601(self.created_at)

    @classmethod
    def from_json(cls, raw: str) -> "IntelligenceRecord":
        if not isinstance(raw, str):
            raise ValueError("JSON input must be a string")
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
        try:
            prior_f = float(prior)
            if not math.isfinite(prior_f):
                raise ValueError
        except (TypeError, ValueError):
            raise ValueError("prior_belief must be a finite number in [0, 1]")
        evidence_raw = data.get("evidence", [])
        if not isinstance(evidence_raw, list):
            raise ValueError("evidence must be a list")
        evidence: List[Evidence] = []
        for item in evidence_raw:
            if not isinstance(item, dict):
                raise ValueError("evidence item must be object")
            try:
                evidence.append(
                    Evidence(
                        claim=item.get("claim", ""),
                        source=item.get("source", ""),
                        reliability=item.get("reliability", 0.0),
                        independent=item.get("independent", True),
                        weight=item.get("weight", 1.0),
                    )
                )
            except ValueError:
                raise
        alts_raw = data.get("alternatives", [])
        if not isinstance(alts_raw, list):
            raise ValueError("alternatives must be a list")
        for a in alts_raw:
            if not isinstance(a, str):
                raise ValueError("alternatives items must be strings")
        created_at = data.get("created_at")
        record_id = data.get("record_id")
        if created_at is not None and not isinstance(created_at, str):
            raise ValueError("created_at must be a non-empty string")
        return cls(
            question=question,
            evidence=evidence,
            prior_belief=prior_f,
            alternatives=alts_raw,
            record_id=record_id if isinstance(record_id, str) else None,
            created_at=created_at,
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
            ranked_actions = [
                {"action": "Collect more evidence", "utility": 0.0, "risk": 1.0}
            ]
            recommended_action = "Collect more evidence"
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
            expected_utility = decision_confidence  # simple mapping

            # Status logic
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
            recommended_action = ranked_actions[0]["action"] if ranked_actions else None

            suggestions = []
            if any("Continue monitoring" in a["action"] for a in ranked_actions):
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
            "evidence_summary": evidence_summary,
            "top_claim": top_claim,
            "competing_claims": competing_claims,
            "alternatives": list(self.alternatives),
            "conclusion": conclusion,
        }
        return report


def validate_analysis_report(report: Dict[str, Any]) -> List[str]:
    violations: List[str] = []
    required = [
        "version", "record_id", "status", "question", "confidence",
        "decision_confidence", "stability", "suggestions", "audit_trail",
        "created_at", "analyzed_at", "fingerprint", "expected_utility",
        "risk_adjusted_confidence", "ranked_actions", "recommended_action",
        "evidence_summary",
    ]
    for key in required:
        if key not in report:
            violations.append(f"missing required field: {key}")
    status = report.get("status")
    if status not in ("PROVISIONAL_FINDING", "CONFLICTING_EVIDENCE", "INSUFFICIENT_EVIDENCE"):
        violations.append(f"invalid status: {status}")
    ra = report.get("recommended_action")
    if ra is not None and not isinstance(ra, str):
        violations.append("recommended_action must be a string or null")
    return violations


def analyze_json(raw: str) -> Dict[str, Any]:
    rec = IntelligenceRecord.from_json(raw)
    return rec.analyze()


def report_to_markdown(report: Dict[str, Any]) -> str:
    lines = [
        "# MFR Analysis Report",
        "",
        f"**Status:** {report.get('status')}",
        f"**Stability:** {report.get('stability')}",
        f"**Confidence:** {report.get('confidence'):.3f}",
        f"**Prior belief:** {report.get('prior_belief')}",
        "",
        "## Top Claim",
    ]
    top = report.get("top_claim")
    if top:
        lines.append(f"- Claim: {top.get('claim')}")
        lines.append(f"- Posterior mean: {top.get('posterior_mean')}")
    else:
        lines.append("- None")
    lines.append("")
    lines.append("## Ranked Actions")
    for act in report.get("ranked_actions", []):
        lines.append(f"- {act.get('action')} (utility={act.get('utility')}, risk={act.get('risk')})")
    lines.append("")
    lines.append(f"**Fingerprint:** `{report.get('fingerprint')}`")
    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mfr-core",
        description="MFR Adaptive Intelligence Core Pro — evidence analysis CLI",
    )
    parser.add_argument("--version", action="store_true", help="Show version and exit")
    parser.add_argument("--demo", action="store_true", help="Run a built-in demo analysis")
    parser.add_argument("--markdown", action="store_true", help="Output markdown report")
    parser.add_argument("--validate", action="store_true", help="Validate the report against the contract")
    parser.add_argument("file", nargs="?", help="JSON file to analyze (or use stdin)")
    args = parser.parse_args(argv)

    if args.version:
        print(VERSION)
        return 0

    if args.demo:
        demo_evidence = [
            Evidence("yes", "demo-a", 0.95, independent=True),
            Evidence("yes", "demo-b", 0.93, independent=True),
            Evidence("yes", "demo-c", 0.90, independent=True),
        ]
        rec = IntelligenceRecord(question="Is the demo system reliable?", evidence=demo_evidence)
        report = rec.analyze()
        violations = validate_analysis_report(report) if args.validate else []
        if args.validate and violations:
            print("VALIDATION FAILURES:", file=sys.stderr)
            for v in violations:
                print(f"  - {v}", file=sys.stderr)
            return 1
        if args.markdown:
            print(report_to_markdown(report))
        else:
            print(json.dumps(report, indent=2))
        return 0

    raw: Optional[str] = None
    if args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as f:
                raw = f.read()
        except OSError as exc:
            print(f"Error reading file: {exc}", file=sys.stderr)
            return 1
    else:
        if sys.stdin.isatty():
            print("No input provided. Use a file path, pipe JSON, or --demo.", file=sys.stderr)
            parser.print_usage(sys.stderr)
            return 1
        raw = sys.stdin.read()

    if not raw or not raw.strip():
        print("No input provided.", file=sys.stderr)
        return 1

    try:
        report = analyze_json(raw)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.validate:
        violations = validate_analysis_report(report)
        if violations:
            print("VALIDATION FAILURES:", file=sys.stderr)
            for v in violations:
                print(f"  - {v}", file=sys.stderr)
            return 1

    if args.markdown:
        print(report_to_markdown(report))
    else:
        print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
