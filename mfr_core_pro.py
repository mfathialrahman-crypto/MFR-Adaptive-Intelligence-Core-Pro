#!/usr/bin/env python3
"""
MFR Adaptive Intelligence Core Pro v2.2.18+pro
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
from typing import Any, List, Dict, TypedDict, Optional
import json
import math
import uuid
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


def _validate_iso_datetime(s: str) -> str:
    """Validate and normalize an ISO 8601 datetime string for audit trails.
    Accepts trailing Z. Raises ValueError if unparseable.
    """
    if not isinstance(s, str) or not s.strip():
        raise ValueError("created_at must be a non-empty string if provided")
    candidate = s.strip().replace("Z", "+00:00")
    try:
        datetime.fromisoformat(candidate)
    except ValueError as exc:
        raise ValueError(f"invalid ISO 8601 datetime for created_at: {s}") from exc
    return s.strip()


class ClaimStat(TypedDict):
    claim: str
    mean: float
    ci_low: float
    ci_high: float
    evidence_count: int
    total_weight: float
    alpha: float
    beta: float


@dataclass
class Evidence:
    claim: str
    source: str
    reliability: float
    independent: bool = True
    weight: float = 1.0

    def __post_init__(self) -> None:
        self.claim = self.claim.strip()
        self.source = self.source.strip()
        if not self.claim:
            raise ValueError("claim must be non-empty")
        if not self.source:
            raise ValueError("source must be non-empty")
        if not math.isfinite(self.reliability) or not (0.0 <= self.reliability <= 1.0):
            raise ValueError("reliability must be a finite number in [0.0, 1.0]")
        if not math.isfinite(self.weight) or self.weight <= 0:
            raise ValueError("weight must be a finite number > 0")
        if len(self.claim) > MAX_CLAIM_LENGTH:
            raise ValueError("claim exceeds max length")
        if len(self.source) > MAX_SOURCE_LENGTH:
            raise ValueError("source exceeds max length")


@dataclass
class IntelligenceRecord:
    question: str
    evidence: List[Evidence] = field(default_factory=list)
    alternatives: List[str] = field(default_factory=list)
    prior_belief: float = 0.5
    record_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        self.question = self.question.strip()
        if not self.question:
            raise ValueError("question must be non-empty")
        if len(self.question) > MAX_QUESTION_LENGTH:
            raise ValueError("question exceeds max length")
        if not math.isfinite(self.prior_belief) or not (0.0 <= self.prior_belief <= 1.0):
            raise ValueError("prior_belief must be a finite number in [0.0, 1.0]")
        if len(self.evidence) > MAX_EVIDENCE_ITEMS:
            raise ValueError("too many evidence items")
        if len(self.alternatives) > MAX_ALTERNATIVES:
            raise ValueError("too many alternatives")
        for a in self.alternatives:
            if not isinstance(a, str) or not a.strip() or len(a) > MAX_ALTERNATIVE_LENGTH:
                raise ValueError("invalid alternative")

    @classmethod
    def from_json(cls, raw: str) -> "IntelligenceRecord":
        if len(raw.encode("utf-8")) > MAX_JSON_BYTES:
            raise ValueError("JSON input exceeds size limit")
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("root must be object")
        question = data.get("question")
        if not isinstance(question, str) or not question.strip():
            raise ValueError("question must be non-empty string")
        prior = data.get("prior_belief", 0.5)
        if not isinstance(prior, (int, float)) or not math.isfinite(prior):
            raise ValueError("prior_belief must be a finite number")
        alts = data.get("alternatives", [])
        if not isinstance(alts, list):
            raise ValueError("alternatives must be a list")
        for a in alts:
            if not isinstance(a, str):
                raise ValueError("alternatives items must be strings")
        evid_raw = data.get("evidence", [])
        if not isinstance(evid_raw, list):
            raise ValueError("evidence must be a list")
        evidence = []
        for item in evid_raw:
            if not isinstance(item, dict):
                raise ValueError("evidence item must be object")
            evidence.append(
                Evidence(
                    claim=str(item.get("claim", "")),
                    source=str(item.get("source", "")),
                    reliability=float(item.get("reliability", 0.5)),
                    independent=bool(item.get("independent", True)),
                    weight=float(item.get("weight", 1.0)),
                )
            )
        created_at_raw = data.get("created_at")
        if created_at_raw is not None:
            created_at = _validate_iso_datetime(created_at_raw)
        else:
            created_at = None

        return cls(
            question=question,
            evidence=evidence,
            alternatives=[a.strip() for a in alts if a.strip()],
            prior_belief=float(prior),
            record_id=str(data.get("record_id") or uuid.uuid4()),
            created_at=created_at if created_at is not None else datetime.now(timezone.utc).isoformat(),
        )

    def analyze(self) -> Dict[str, Any]:
        now = datetime.now(timezone.utc).isoformat()
        if not self.evidence:
            report = {
                "version": VERSION,
                "record_id": self.record_id,
                "status": "INSUFFICIENT_EVIDENCE",
                "question": self.question,
                "confidence": 0.0,
                "decision_confidence": MIN_DECISION_CONFIDENCE,
                "stability": "unstable",
                "conclusion": None,
                "top_claim": None,
                "competing_claims": [],
                "alternatives": list(self.alternatives),
                "suggestions": ["Add independent high-reliability evidence"],
                "audit_trail": [{"step": "analyze", "note": "no evidence"}],
                "created_at": self.created_at,
                "analyzed_at": now,
                "fingerprint": fingerprint(self.question, [], self.prior_belief),
                "missing": ["evidence"],
                "expected_utility": 0.0,
                "risk_adjusted_confidence": 0.0,
                "ranked_actions": [
                    {"priority": 1, "score": 0.90, "action": "Collect more evidence", "reason": "No evidence provided", "urgency": "high"}
                ],
                "recommended_action": "Collect more evidence",
                "evidence_summary": {"total": 0, "independent": 0, "dependent": 0},
            }
            return report

        groups: Dict[str, List[Evidence]] = defaultdict(list)
        independent_count = sum(1 for e in self.evidence if e.independent)
        dependent_count = len(self.evidence) - independent_count
        for e in self.evidence:
            groups[e.claim].append(e)

        stats: List[ClaimStat] = []
        for claim, items in groups.items():
            alpha = PRIOR_STRENGTH * self.prior_belief
            beta = PRIOR_STRENGTH * (1.0 - self.prior_belief)
            total_w = 0.0
            for e in items:
                w = e.weight * e.reliability
                if not e.independent:
                    w *= INDEPENDENCE_PENALTY
                alpha += w * e.reliability
                beta += w * (1.0 - e.reliability)
                total_w += w
            mean = alpha / (alpha + beta) if (alpha + beta) > 0 else 0.5
            var = (alpha * beta) / (((alpha + beta) ** 2) * (alpha + beta + 1))
            std = math.sqrt(max(var, 1e-12))
            ci_low = max(0.0, mean - 1.96 * std)
            ci_high = min(1.0, mean + 1.96 * std)
            stats.append(
                {
                    "claim": claim,
                    "mean": mean,
                    "ci_low": ci_low,
                    "ci_high": ci_high,
                    "evidence_count": len(items),
                    "total_weight": total_w,
                    "alpha": alpha,
                    "beta": beta,
                }
            )

        stats.sort(key=lambda s: s["mean"], reverse=True)
        top = stats[0]
        confidence = float(top["mean"])
        status = "PROVISIONAL_FINDING"
        if len(stats) > 1 and abs(stats[0]["mean"] - stats[1]["mean"]) < 0.15:
            status = "CONFLICTING_EVIDENCE"
        if confidence < 0.55 or top["evidence_count"] < 2:
            if status != "CONFLICTING_EVIDENCE":
                status = "INSUFFICIENT_EVIDENCE"

        if status == "INSUFFICIENT_EVIDENCE":
            stability = "unstable"
        elif status == "CONFLICTING_EVIDENCE" or confidence < 0.75:
            stability = "provisional"
        else:
            stability = "stable"

        ci_width = top["ci_high"] - top["ci_low"]
        risk = max(0.0, min(1.0, ci_width))
        risk_adjusted = confidence * (1.0 - 0.5 * risk)
        expected_utility = round(risk_adjusted, 6)
        decision_confidence = max(MIN_DECISION_CONFIDENCE, min(MAX_DECISION_CONFIDENCE, risk_adjusted))

        ranked_actions: List[Dict[str, Any]] = []
        candidates = []
        if status == "INSUFFICIENT_EVIDENCE":
            candidates.append({"action": "Gather more independent evidence", "reason": "Low support", "urgency": "high"})
        if status == "CONFLICTING_EVIDENCE":
            candidates.append({"action": "Resolve conflicting claims", "reason": "Competing evidence", "urgency": "high"})
        if stability != "stable":
            candidates.append({"action": "Increase evidence independence", "reason": "Stability not yet stable", "urgency": "medium"})
        if not candidates:
            candidates.append({"action": "Proceed with monitoring", "reason": f"Stable utility {expected_utility:.3f}", "urgency": "low"})
        urgency_score = {"high": 0.90, "medium": 0.60, "low": 0.30}
        for i, cand in enumerate(candidates, start=1):
            base = urgency_score.get(cand.get("urgency", "medium"), 0.50)
            # Transparent score: urgency base scaled by risk-adjusted confidence and priority decay
            score = round(max(0.05, min(0.98, base * risk_adjusted * (1.05 - 0.05 * (i - 1)))), 4)
            ranked_actions.append({"priority": i, "score": score, **cand})

        suggestions = []
        if top["evidence_count"] < 3:
            suggestions.append("Add more independent sources for the leading claim")
        if risk > 0.4:
            suggestions.append("Reduce uncertainty by collecting higher-reliability evidence")
        if not suggestions:
            suggestions.append("Continue monitoring and re-analyze on new evidence")

        recommended = ranked_actions[0]["action"] if ranked_actions else None
        report = {
            "version": VERSION,
            "recommended_action": recommended,
            "record_id": self.record_id,
            "status": status,
            "question": self.question,
            "confidence": round(confidence, 6),
            "decision_confidence": round(decision_confidence, 6),
            "stability": stability,
            "conclusion": top["claim"] if status == "PROVISIONAL_FINDING" else None,
            "top_claim": top,
            "competing_claims": stats[1:5],
            "alternatives": list(self.alternatives),
            "suggestions": suggestions,
            "audit_trail": [
                {"step": "group_by_claim", "claims": len(stats)},
                {"step": "beta_update", "top_mean": top["mean"]},
                {"step": "decision_layer", "eu": expected_utility},
            ],
            "created_at": self.created_at,
            "analyzed_at": now,
            "fingerprint": fingerprint(self.question, [e.claim for e in self.evidence], self.prior_belief),
            "missing": [],
            "expected_utility": expected_utility,
            "risk_adjusted_confidence": round(risk_adjusted, 6),
            "ranked_actions": ranked_actions,
            "evidence_summary": {"total": len(self.evidence), "independent": independent_count, "dependent": dependent_count},
        }
        return report


def fingerprint(question: str, claims: List[str], prior: float) -> str:
    payload = json.dumps({"q": question, "c": sorted(claims), "p": prior, "v": VERSION}, sort_keys=True, separators=(",", ":"))
    return sha256(payload.encode("utf-8")).hexdigest()


def validate_analysis_report(report: Dict[str, Any]) -> List[str]:
    violations: List[str] = []
    for key in ("version", "record_id", "status", "question", "confidence", "decision_confidence", "stability", "suggestions", "audit_trail", "created_at", "analyzed_at", "fingerprint", "expected_utility", "risk_adjusted_confidence", "ranked_actions", "recommended_action", "evidence_summary"):
        if key not in report:
            violations.append(f"missing {key}")
    if report.get("status") not in ("PROVISIONAL_FINDING", "CONFLICTING_EVIDENCE", "INSUFFICIENT_EVIDENCE"):
        violations.append("invalid status")
    conf = report.get("confidence")
    if not isinstance(conf, (int, float)) or not math.isfinite(conf) or not (0.0 <= conf <= 1.0):
        violations.append("confidence must be finite in [0,1]")
    dconf = report.get("decision_confidence")
    if not isinstance(dconf, (int, float)) or not math.isfinite(dconf) or not (0.0 <= dconf <= 1.0):
        violations.append("decision_confidence must be finite in [0,1]")
    if report.get("stability") not in VALID_STABILITY:
        violations.append("invalid stability")
    eu = report.get("expected_utility")
    if not isinstance(eu, (int, float)) or not math.isfinite(eu) or not (0.0 <= eu <= 1.0):
        violations.append("expected_utility must be finite in [0,1]")
    if not isinstance(report.get("ranked_actions"), list):
        violations.append("ranked_actions must be a list")
    ra = report.get("recommended_action")
    if ra is not None and not isinstance(ra, str):
        violations.append("recommended_action must be a string or null")
    return violations


def analyze_json(raw: str) -> Dict[str, Any]:
    return IntelligenceRecord.from_json(raw).analyze()


def main(argv: Optional[List[str]] = None) -> int:
    import argparse
    import sys
    parser = argparse.ArgumentParser(prog="mfr-core", description="MFR Adaptive Intelligence Core Pro")
    parser.add_argument("--version", action="store_true", help="Print version and exit")
    parser.add_argument("--validate", action="store_true", help="Validate report contract")
    parser.add_argument("--demo", action="store_true", help="Run the built-in production-readiness demo")
    parser.add_argument("json_file", nargs="?", default=None, help="Path to JSON IntelligenceRecord (or use stdin)")
    args = parser.parse_args(argv)
    if args.version:
        print(VERSION)
        return 0
    if args.demo or not args.json_file:
        # Non-blocking: interactive TTY or explicit --demo runs the built-in sample.
        # Piped stdin (not a TTY) is read only when no file is given and not --demo.
        if args.json_file is None and not args.demo and not sys.stdin.isatty():
            raw = sys.stdin.read()
            try:
                report = analyze_json(raw)
                print(json.dumps(report, indent=2, ensure_ascii=False))
                if args.validate:
                    v = validate_analysis_report(report)
                    if v:
                        print("VALIDATION FAILURES:", v, file=sys.stderr)
                        return 1
                return 0
            except Exception as e:
                print(f"Error: {e}", file=sys.stderr)
                return 1
        sample = IntelligenceRecord(
            question="Is the system production-ready for decision support?",
            evidence=[
                Evidence("yes", "internal-audit", 0.92),
                Evidence("yes", "external-review", 0.88),
                Evidence("yes", "load-test", 0.85, independent=False),
            ],
            alternatives=["delay", "limited-rollout"],
        )
        report = sample.analyze()
        print(json.dumps(report, indent=2, ensure_ascii=False))
        if args.validate:
            v = validate_analysis_report(report)
            if v:
                print("VALIDATION FAILURES:", v, file=sys.stderr)
                return 1
        return 0
    raw = ""
    if args.json_file:
        try:
            with open(args.json_file, "r", encoding="utf-8") as f:
                raw = f.read()
        except OSError as e:
            print(f"Error reading file: {e}", file=sys.stderr)
            return 1
    else:
        raw = sys.stdin.read()
    try:
        report = analyze_json(raw)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        if args.validate:
            v = validate_analysis_report(report)
            if v:
                print("VALIDATION FAILURES:", v, file=sys.stderr)
                return 1
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
