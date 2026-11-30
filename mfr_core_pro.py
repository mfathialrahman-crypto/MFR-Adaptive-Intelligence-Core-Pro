"""MFR Adaptive Intelligence Core Pro — zero-dependency public Bayesian evidence engine.

Evidence → Bayesian update → verification → ranked actions → audit trail.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Final, Sequence

from version import VERSION

MIN_DECISION_CONFIDENCE: Final[float] = 0.15
MAX_DECISION_CONFIDENCE: Final[float] = 0.95
STABLE_THRESHOLD: Final[float] = 0.75
PROVISIONAL_THRESHOLD: Final[float] = 0.45


def _utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def _sha256(data: str) -> str:
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


@dataclass
class Evidence:
    claim: str
    source: str
    reliability: float  # 0..1
    independent: bool = True
    weight: float = 1.0

    def __post_init__(self) -> None:
        self.reliability = _clamp(float(self.reliability), 0.0, 1.0)
        self.weight = max(0.0, float(self.weight))


@dataclass
class IntelligenceRecord:
    question: str
    prior_belief: float = 0.5
    evidence: list[Evidence] = field(default_factory=list)
    alternatives: list[str] = field(default_factory=list)
    record_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = field(default_factory=_utcnow)

    def __post_init__(self) -> None:
        self.prior_belief = _clamp(float(self.prior_belief), 0.0, 1.0)
        self.evidence = [e if isinstance(e, Evidence) else Evidence(**e) for e in self.evidence]

    def analyze(self) -> dict[str, Any]:
        """Produce a decision-contract report matching analysis.schema.json."""
        analyzed_at = _utcnow()
        audit: list[dict[str, Any]] = [
            {"event": "analysis_started", "at": analyzed_at, "prior": self.prior_belief}
        ]

        if not self.evidence:
            return self._build_report(
                status="INSUFFICIENT_EVIDENCE",
                confidence=self.prior_belief,
                conclusion=None,
                top_claim=None,
                competing_claims=[],
                suggestions=["Collect independent evidence before deciding."],
                ranked_actions=[{
                    "priority": 1,
                    "action": "Gather evidence",
                    "reason": "No evidence provided",
                    "urgency": "high",
                }],
                audit=audit,
                analyzed_at=analyzed_at,
                missing=["evidence"],
            )

        # Group by claim for independence check
        claims: dict[str, list[Evidence]] = {}
        for ev in self.evidence:
            claims.setdefault(ev.claim, []).append(ev)

        # Bayesian update per distinct claim (log-odds space for numerical stability)
        prior_odds = self.prior_belief / max(1e-9, 1.0 - self.prior_belief)
        log_odds = 0.0
        independent_count = 0
        for claim, group in claims.items():
            # Use strongest independent or average weighted reliability
            reliabilities = [e.reliability * e.weight for e in group if e.independent]
            if not reliabilities:
                reliabilities = [e.reliability * e.weight for e in group]
            strength = max(reliabilities) if reliabilities else 0.0
            # Likelihood ratio approximation: higher reliability → stronger support
            lr = 1.0 + strength * 4.0  # soft mapping 1..5
            log_odds += (strength if any(e.independent for e in group) else strength * 0.5)
            independent_count += sum(1 for e in group if e.independent)
            audit.append({
                "event": "claim_updated",
                "claim": claim[:80],
                "strength": round(strength, 3),
                "sources": len(group),
            })

        posterior = 1.0 / (1.0 + 1.0 / max(1e-9, prior_odds * (1.0 + log_odds)))
        # Soften if low independence
        if independent_count < 2:
            posterior = (posterior + self.prior_belief) / 2.0

        confidence = _clamp(posterior, 0.0, 1.0)
        decision_confidence = _clamp(confidence, MIN_DECISION_CONFIDENCE, MAX_DECISION_CONFIDENCE)

        # Status
        unique_claims = list(claims.keys())
        if len(unique_claims) > 1 and abs(confidence - 0.5) < 0.15:
            status = "CONFLICTING_EVIDENCE"
        elif confidence < 0.3 or independent_count < 1:
            status = "INSUFFICIENT_EVIDENCE"
        else:
            status = "PROVISIONAL_FINDING"

        # Stability
        if status == "PROVISIONAL_FINDING" and confidence >= STABLE_THRESHOLD:
            stability = "stable"
        elif confidence >= PROVISIONAL_THRESHOLD:
            stability = "provisional"
        else:
            stability = "unstable"

        # Top claim = highest support
        top_claim_text = max(claims, key=lambda c: max(e.reliability for e in claims[c]))
        top_claim = {"claim": top_claim_text, "support": round(confidence, 3)}

        # Expected utility & risk-adjusted (CI width proxy = 1 - avg reliability)
        avg_rel = sum(e.reliability for e in self.evidence) / len(self.evidence)
        ci_width = _clamp(1.0 - avg_rel, 0.05, 0.6)
        risk_adjusted = _clamp(confidence * (1.0 - ci_width * 0.5), 0.0, 1.0)
        expected_utility = _clamp(risk_adjusted * (0.6 + 0.4 * avg_rel), 0.0, 1.0)

        # Ranked actions
        ranked: list[dict[str, Any]] = []
        if status != "PROVISIONAL_FINDING" or confidence < 0.7:
            ranked.append({
                "priority": 1,
                "action": "Seek additional independent evidence",
                "reason": f"Status={status}, confidence={confidence:.2f}",
                "urgency": "high" if confidence < 0.5 else "medium",
            })
        ranked.append({
            "priority": len(ranked) + 1,
            "action": "Record decision with audit trail",
            "reason": "Every analysis must leave a replayable trace",
            "urgency": "low",
        })
        if self.alternatives:
            ranked.append({
                "priority": len(ranked) + 1,
                "action": "Evaluate listed alternatives",
                "reason": "Alternatives supplied by caller",
                "urgency": "medium",
            })

        suggestions = [
            "Treat conclusion as provisional until more independent evidence arrives.",
            "Verify source reliability before increasing weight.",
        ]
        if independent_count < 2:
            suggestions.insert(0, "Increase number of independent sources.")

        conclusion = (
            f"Provisional support for: {top_claim_text}"
            if status == "PROVISIONAL_FINDING"
            else None
        )

        report = self._build_report(
            status=status,
            confidence=round(confidence, 4),
            decision_confidence=round(decision_confidence, 4),
            stability=stability,
            conclusion=conclusion,
            top_claim=top_claim,
            competing_claims=[{"claim": c} for c in unique_claims if c != top_claim_text],
            suggestions=suggestions,
            ranked_actions=ranked,
            audit=audit,
            analyzed_at=analyzed_at,
            expected_utility=round(expected_utility, 4),
            risk_adjusted_confidence=round(risk_adjusted, 4),
            missing=[] if independent_count >= 2 else ["independent_sources"],
        )
        # Fingerprint over canonical JSON (excluding fingerprint itself)
        payload = json.dumps({k: v for k, v in report.items() if k != "fingerprint"}, sort_keys=True, default=str)
        report["fingerprint"] = _sha256(payload)
        return report

    def _build_report(self, **kwargs: Any) -> dict[str, Any]:
        base = {
            "version": VERSION,
            "record_id": self.record_id,
            "question": self.question,
            "confidence": kwargs.get("confidence", self.prior_belief),
            "decision_confidence": kwargs.get("decision_confidence", _clamp(self.prior_belief, MIN_DECISION_CONFIDENCE, MAX_DECISION_CONFIDENCE)),
            "stability": kwargs.get("stability", "unstable"),
            "status": kwargs["status"],
            "suggestions": kwargs.get("suggestions", []),
            "audit_trail": kwargs.get("audit", []),
            "created_at": self.created_at,
            "analyzed_at": kwargs["analyzed_at"],
            "fingerprint": "0" * 64,  # placeholder, overwritten
            "expected_utility": kwargs.get("expected_utility", 0.0),
            "risk_adjusted_confidence": kwargs.get("risk_adjusted_confidence", 0.0),
            "ranked_actions": kwargs.get("ranked_actions", []),
            "conclusion": kwargs.get("conclusion"),
            "top_claim": kwargs.get("top_claim"),
            "competing_claims": kwargs.get("competing_claims", []),
            "alternatives": self.alternatives,
            "missing": kwargs.get("missing", []),
        }
        return base


def load_from_json(path: str) -> IntelligenceRecord:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return IntelligenceRecord(
        question=data["question"],
        prior_belief=data.get("prior_belief", 0.5),
        evidence=data.get("evidence", []),
        alternatives=data.get("alternatives", []),
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mfr-core",
        description="MFR Adaptive Intelligence Core Pro — Bayesian evidence analyzer (zero-dependency).",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    parser.add_argument("--input", "-i", help="Path to JSON record (default: sample_record.json if present)")
    parser.add_argument("--json", action="store_true", help="Emit raw JSON report")
    args = parser.parse_args(argv)

    path = args.input or "sample_record.json"
    try:
        record = load_from_json(path)
    except FileNotFoundError:
        print(f"No input file at {path}. Running built-in demo.", file=sys.stderr)
        record = IntelligenceRecord(
            question="Is the public core reliable for evidence analysis?",
            prior_belief=0.5,
            evidence=[
                Evidence("All tests pass with high coverage", "local pytest", 0.95, True, 1.0),
                Evidence("All tests pass with high coverage", "CI workflow", 0.92, True, 1.0),
                Evidence("Type checking is clean", "mypy --strict", 0.9, True, 0.8),
            ],
            alternatives=["Insufficient evidence", "Conflicting signals"],
        )
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"Invalid input: {exc}", file=sys.stderr)
        return 2

    report = record.analyze()
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"MFR Adaptive Intelligence Core Pro {VERSION}")
        print(f"Question: {report['question']}")
        print(f"Status: {report['status']}")
        print(f"Confidence: {report['confidence']:.3f}  (decision: {report['decision_confidence']:.3f})")
        print(f"Stability: {report['stability']}")
        print(f"Expected utility: {report['expected_utility']:.3f}")
        if report.get("conclusion"):
            print(f"Conclusion: {report['conclusion']}")
        print("Ranked actions:")
        for act in report["ranked_actions"]:
            print(f"  {act['priority']}. [{act['urgency']}] {act['action']} — {act['reason']}")
        print(f"Fingerprint: {report['fingerprint'][:16]}…")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
