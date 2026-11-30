"""MFR Adaptive Intelligence Core Pro — transparent Bayesian evidence engine.

Zero-dependency (stdlib only). Evidence → Bayesian update → verification →
self-improvement suggestions. Public MIT package of the FathiMind ecosystem.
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

# Decision-contract bounds (FathiMind)
MIN_DECISION_CONFIDENCE: Final[float] = 0.15
MAX_DECISION_CONFIDENCE: Final[float] = 0.95
HIGH_CONFIDENCE_THRESHOLD: Final[float] = 0.75
LOW_CONFIDENCE_THRESHOLD: Final[float] = 0.35
CONFLICT_DELTA: Final[float] = 0.15

URGENCY_SCORE: Final[dict[str, int]] = {"high": 3, "medium": 2, "low": 1}


@dataclass
class Evidence:
    """Single piece of evidence with reliability and independence."""

    claim: str
    source: str
    reliability: float  # 0.0–1.0
    independent: bool = True
    weight: float = 1.0

    def __post_init__(self) -> None:
        self.reliability = max(0.0, min(1.0, float(self.reliability)))
        self.weight = max(0.0, float(self.weight))


@dataclass
class IntelligenceRecord:
    """Core record that performs Bayesian evidence analysis."""

    question: str
    prior_belief: float = 0.5
    evidence: list[Evidence] = field(default_factory=list)
    alternatives: list[str] = field(default_factory=list)
    record_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def __post_init__(self) -> None:
        self.prior_belief = max(0.0, min(1.0, float(self.prior_belief)))
        # Normalize evidence dicts if needed
        normalized: list[Evidence] = []
        for e in self.evidence:
            if isinstance(e, dict):
                normalized.append(Evidence(**e))
            elif isinstance(e, Evidence):
                normalized.append(e)
            else:
                raise TypeError(f"Invalid evidence item: {type(e)}")
        self.evidence = normalized

    def analyze(self) -> dict[str, Any]:
        """Run full analysis and return schema-compliant report."""
        analyzed_at = datetime.now(timezone.utc).isoformat()
        audit: list[dict[str, Any]] = []

        # Start with prior
        posterior = self.prior_belief
        audit.append(
            {
                "step": "prior",
                "value": posterior,
                "note": "Initial belief before evidence",
            }
        )

        claim_scores: dict[str, float] = {}
        if not self.evidence:
            status = "INSUFFICIENT_EVIDENCE"
            confidence = posterior
            top_claim = None
            competing: list[dict[str, Any]] = []
            suggestions = [
                "Collect at least one independent piece of evidence with reliability ≥ 0.7"
            ]
            ranked_actions = self._build_ranked_actions(
                status, confidence, missing=["evidence"]
            )
        else:
            # Group by claim for competing evaluation
            for ev in self.evidence:
                claim_scores.setdefault(ev.claim, 0.0)
                # Likelihood contribution scaled by reliability and weight
                likelihood = ev.reliability * ev.weight
                if ev.independent:
                    # Sequential Bayesian update (simplified Bernoulli-like)
                    # Treat reliability as P(evidence | true) proxy
                    prior = posterior
                    # Odds update
                    odds = prior / max(1e-9, 1.0 - prior)
                    lr = (0.5 + likelihood) / max(0.5, 1.0 - likelihood)  # soft LR
                    new_odds = odds * lr
                    posterior = new_odds / (1.0 + new_odds)
                    posterior = max(0.01, min(0.99, posterior))
                else:
                    # Dependent: smaller update
                    posterior = posterior * 0.7 + likelihood * 0.3
                claim_scores[ev.claim] = claim_scores.get(ev.claim, 0.0) + likelihood
                audit.append(
                    {
                        "step": "evidence_update",
                        "claim": ev.claim,
                        "source": ev.source,
                        "reliability": ev.reliability,
                        "independent": ev.independent,
                        "posterior_after": round(posterior, 6),
                        "note": "Bayesian-style sequential update",
                    }
                )

            # Determine top claim
            if claim_scores:
                top_claim_name = max(claim_scores, key=claim_scores.get)  # type: ignore[arg-type]
                top_score = claim_scores[top_claim_name]
                top_claim = {
                    "claim": top_claim_name,
                    "score": round(top_score, 4),
                    "supporting_sources": [
                        e.source for e in self.evidence if e.claim == top_claim_name
                    ],
                }
                competing = [
                    {"claim": c, "score": round(s, 4)}
                    for c, s in sorted(
                        claim_scores.items(), key=lambda x: -x[1]
                    )
                    if c != top_claim_name
                ]
            else:
                top_claim = None
                competing = []

            confidence = posterior

            # Status logic
            if len(claim_scores) > 1:
                scores = sorted(claim_scores.values(), reverse=True)
                if len(scores) >= 2 and abs(scores[0] - scores[1]) < CONFLICT_DELTA:
                    status = "CONFLICTING_EVIDENCE"
                elif confidence >= HIGH_CONFIDENCE_THRESHOLD:
                    status = "PROVISIONAL_FINDING"
                else:
                    status = "INSUFFICIENT_EVIDENCE"
            else:
                if confidence >= HIGH_CONFIDENCE_THRESHOLD and len(self.evidence) >= 2:
                    status = "PROVISIONAL_FINDING"
                elif confidence < LOW_CONFIDENCE_THRESHOLD:
                    status = "INSUFFICIENT_EVIDENCE"
                else:
                    status = "PROVISIONAL_FINDING"

            suggestions = self._suggest_improvements(status, confidence, claim_scores)
            missing = []
            if status == "INSUFFICIENT_EVIDENCE":
                missing.append("stronger_independent_evidence")
            if status == "CONFLICTING_EVIDENCE":
                missing.append("resolving_evidence")
            ranked_actions = self._build_ranked_actions(status, confidence, missing)

        # Stability
        if status == "PROVISIONAL_FINDING" and confidence >= HIGH_CONFIDENCE_THRESHOLD:
            stability = "stable"
        elif status == "CONFLICTING_EVIDENCE":
            stability = "unstable"
        else:
            stability = "provisional"

        # Decision confidence (clamped)
        decision_confidence = max(
            MIN_DECISION_CONFIDENCE, min(MAX_DECISION_CONFIDENCE, confidence)
        )

        # Risk-adjusted
        # Approximate CI width as inverse of evidence count / reliability
        n = max(1, len(self.evidence))
        avg_rel = (
            sum(e.reliability for e in self.evidence) / n if self.evidence else 0.5
        )
        ci_width = max(0.05, 0.4 / (n * avg_rel + 0.1))
        risk_adjusted_confidence = max(0.0, min(1.0, confidence * (1.0 - ci_width)))
        expected_utility = risk_adjusted_confidence * 0.85 + (1.0 - ci_width) * 0.15
        expected_utility = max(0.0, min(1.0, expected_utility))

        # Fingerprint of canonical input
        fingerprint = self._fingerprint()

        report: dict[str, Any] = {
            "version": VERSION,
            "record_id": self.record_id,
            "status": status,
            "question": self.question,
            "confidence": round(confidence, 6),
            "decision_confidence": round(decision_confidence, 6),
            "stability": stability,
            "conclusion": top_claim["claim"] if top_claim else None,
            "top_claim": top_claim,
            "competing_claims": competing,
            "alternatives": list(self.alternatives),
            "suggestions": suggestions,
            "audit_trail": audit,
            "created_at": self.created_at,
            "analyzed_at": analyzed_at,
            "fingerprint": fingerprint,
            "missing": missing if "missing" in dir() else [],
            "expected_utility": round(expected_utility, 6),
            "risk_adjusted_confidence": round(risk_adjusted_confidence, 6),
            "ranked_actions": ranked_actions,
        }
        # Ensure missing always present
        if "missing" not in report:
            report["missing"] = []
        return report

    def _suggest_improvements(
        self, status: str, confidence: float, claim_scores: dict[str, float]
    ) -> list[str]:
        suggestions: list[str] = []
        if status == "INSUFFICIENT_EVIDENCE":
            suggestions.append(
                "COLLECT_MORE_EVIDENCE: add independent sources with reliability ≥ 0.8"
            )
        if status == "CONFLICTING_EVIDENCE":
            suggestions.append(
                "RESOLVE_CONFLICT: obtain higher-reliability evidence on competing claims"
            )
        if confidence < HIGH_CONFIDENCE_THRESHOLD:
            suggestions.append(
                "Increase evidence weight or independence to raise posterior confidence"
            )
        if not suggestions:
            suggestions.append(
                "Monitor for new evidence; current finding is provisional and stable"
            )
        return suggestions

    def _build_ranked_actions(
        self, status: str, confidence: float, missing: list[str]
    ) -> list[dict[str, Any]]:
        actions: list[dict[str, Any]] = []
        if "evidence" in missing or status == "INSUFFICIENT_EVIDENCE":
            actions.append(
                {
                    "priority": 1,
                    "action": "COLLECT_MORE_EVIDENCE",
                    "reason": "Insufficient independent evidence to support a decision",
                    "urgency": "high",
                }
            )
        if status == "CONFLICTING_EVIDENCE":
            actions.append(
                {
                    "priority": 1,
                    "action": "RESOLVE_CONFLICTING_EVIDENCE",
                    "reason": "Competing claims have similar support; additional discriminating evidence needed",
                    "urgency": "high",
                }
            )
        if confidence < HIGH_CONFIDENCE_THRESHOLD:
            actions.append(
                {
                    "priority": 2,
                    "action": "STRENGTHEN_EVIDENCE_QUALITY",
                    "reason": "Raise average reliability or independence of supporting evidence",
                    "urgency": "medium",
                }
            )
        actions.append(
            {
                "priority": 3,
                "action": "REVIEW_AUDIT_TRAIL",
                "reason": "Replayable trace available for verification",
                "urgency": "low",
            }
        )
        # Sort by urgency score descending, then by priority ascending
        actions.sort(
            key=lambda a: (-URGENCY_SCORE.get(a["urgency"], 0), a["priority"])
        )
        # Re-assign sequential priorities after sort
        for i, act in enumerate(actions, start=1):
            act["priority"] = i
        return actions

    def _fingerprint(self) -> str:
        """SHA-256 hex of canonical JSON representation of inputs."""
        payload = {
            "question": self.question,
            "prior_belief": self.prior_belief,
            "evidence": [
                {
                    "claim": e.claim,
                    "source": e.source,
                    "reliability": e.reliability,
                    "independent": e.independent,
                    "weight": e.weight,
                }
                for e in self.evidence
            ],
            "alternatives": sorted(self.alternatives),
        }
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def load_from_json(path: str) -> IntelligenceRecord:
    """Load a record from a JSON file matching sample_record.json shape."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return IntelligenceRecord(
        question=data["question"],
        prior_belief=data.get("prior_belief", 0.5),
        evidence=data.get("evidence", []),
        alternatives=data.get("alternatives", []),
    )


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="mfr-core",
        description="MFR Adaptive Intelligence Core Pro — Bayesian evidence analysis",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    parser.add_argument(
        "--json",
        type=str,
        help="Path to JSON record (sample_record.json format) to analyze",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON output",
    )
    args = parser.parse_args(argv)

    if args.json:
        record = load_from_json(args.json)
    else:
        # Built-in demo
        record = IntelligenceRecord(
            question="Is the public core reliable for evidence analysis?",
            prior_belief=0.5,
            evidence=[
                Evidence(
                    claim="All tests pass with high coverage",
                    source="local pytest",
                    reliability=0.95,
                    independent=True,
                    weight=1.0,
                ),
                Evidence(
                    claim="All tests pass with high coverage",
                    source="CI workflow",
                    reliability=0.92,
                    independent=True,
                    weight=1.0,
                ),
                Evidence(
                    claim="Type checking is clean",
                    source="mypy --strict",
                    reliability=0.9,
                    independent=True,
                    weight=0.8,
                ),
            ],
            alternatives=["Insufficient evidence", "Conflicting signals"],
        )

    report = record.analyze()
    indent = 2 if args.pretty else None
    print(json.dumps(report, indent=indent, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
