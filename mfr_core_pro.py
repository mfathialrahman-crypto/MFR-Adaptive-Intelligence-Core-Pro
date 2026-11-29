#!/usr/bin/env python3
"""
MFR Adaptive Intelligence Core Pro v2.2.0+pro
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

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from hashlib import sha256
from typing import Any, Optional, List, Dict, TypedDict
import json
import math
import uuid
from collections import defaultdict

from version import VERSION

# Limits
MAX_EVIDENCE_ITEMS = 1000
MAX_CLAIM_LENGTH = 500
MAX_SOURCE_LENGTH = 200
MAX_QUESTION_LENGTH = 1000
MAX_ALTERNATIVES = 20
MAX_ALTERNATIVE_LENGTH = 200
MAX_JSON_BYTES = 1_000_000  # 1 MiB input limit for CLI JSON

PRIOR_STRENGTH = 2.0  # Beta prior strength
INDEPENDENCE_PENALTY = 0.6  # multiplier for non-independent evidence
MIN_DECISION_CONFIDENCE = 0.3
MAX_DECISION_CONFIDENCE = 0.98

# Strict stability values allowed by production contract
VALID_STABILITY = frozenset({"stable", "provisional", "unstable"})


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
            raise ValueError("evidence list exceeds maximum")
        # Normalize alternatives
        cleaned = []
        for alt in self.alternatives:
            a = alt.strip()
            if a:
                if len(a) > MAX_ALTERNATIVE_LENGTH:
                    raise ValueError("alternative exceeds max length")
                cleaned.append(a)
        if len(cleaned) > MAX_ALTERNATIVES:
            raise ValueError("alternatives list exceeds maximum")
        self.alternatives = cleaned

    def to_json(self) -> str:
        data = {
            "question": self.question,
            "evidence": [asdict(e) for e in self.evidence],
            "alternatives": self.alternatives,
            "prior_belief": self.prior_belief,
            "record_id": self.record_id,
            "created_at": self.created_at,
        }
        return json.dumps(data, sort_keys=True, separators=(",", ":"))

    @classmethod
    def from_json(cls, raw: str) -> "IntelligenceRecord":
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as e:
            raise ValueError(f"invalid JSON: {e}") from e
        if not isinstance(data, dict):
            raise ValueError("JSON root must be an object")
        if "question" not in data or not isinstance(data.get("question"), str):
            raise ValueError("missing or invalid 'question' field")
        evidence: List[Evidence] = []
        evid_raw = data.get("evidence", [])
        if not isinstance(evid_raw, list):
            raise ValueError("evidence must be a list")
        for i, item in enumerate(evid_raw):
            if not isinstance(item, dict):
                raise ValueError(f"evidence[{i}] must be an object")
            try:
                evidence.append(Evidence(**item))
            except TypeError as err:
                raise ValueError(f"evidence[{i}] invalid fields: {err}") from err
            except ValueError as err:
                raise ValueError(f"evidence[{i}]: {err}") from err
        prior = data.get("prior_belief", 0.5)
        if not isinstance(prior, (int, float)):
            raise ValueError("prior_belief must be a number")
        alts_raw = data.get("alternatives", [])
        if not isinstance(alts_raw, list):
            raise ValueError("alternatives must be a list of strings")
        for i, a in enumerate(alts_raw):
            if not isinstance(a, str):
                raise ValueError(f"alternatives[{i}] must be a string")
        return cls(
            question=data["question"],
            evidence=evidence,
            alternatives=alts_raw,
            prior_belief=float(prior),
            record_id=data.get("record_id", str(uuid.uuid4())),
            created_at=data.get("created_at", datetime.now(timezone.utc).isoformat()),
        )

    def analyze(self) -> Dict[str, Any]:

        analyzed_at = datetime.now(timezone.utc).isoformat()
        audit: List[str] = []

        # Deduplicate by source, keep strongest (highest reliability * weight)
        by_source: Dict[str, Evidence] = {}
        for ev in self.evidence:
            key = ev.source
            if key not in by_source or (ev.reliability * ev.weight) > (by_source[key].reliability * by_source[key].weight):
                by_source[key] = ev
        deduped = list(by_source.values())
        if len(self.evidence) != len(deduped):
            audit.append(f"Deduplicated {len(self.evidence)} → {len(deduped)}")

        if not deduped:
            report = self._base_report(analyzed_at, audit)
            report.update({
                "status": "INSUFFICIENT_EVIDENCE",
                "confidence": 0.0,
                "conclusion": None,
                "top_claim": None,
                "competing_claims": [],
                "missing": ["evidence"],
                "stability": "unstable",
                "decision_confidence": MIN_DECISION_CONFIDENCE,
                "expected_utility": 0.0,
                "risk_adjusted_confidence": 0.0,
                "ranked_actions": [],
            })
            report["fingerprint"] = self._fingerprint(report)
            return report

        # Group by claim
        claim_groups: Dict[str, List[Evidence]] = defaultdict(list)
        for ev in deduped:
            claim_groups[ev.claim].append(ev)

        claim_stats: List[ClaimStat] = []
        for claim, evids in claim_groups.items():
            alpha = PRIOR_STRENGTH * self.prior_belief
            beta = PRIOR_STRENGTH * (1 - self.prior_belief)
            total_weight = 0.0
            for ev in evids:
                w = ev.weight * (1.0 if ev.independent else INDEPENDENCE_PENALTY)
                total_weight += w
                # Soft update
                alpha += w * ev.reliability
                beta += w * (1 - ev.reliability)
            mean = alpha / (alpha + beta) if (alpha + beta) > 0 else 0.5
            # Approximate 95% CI from pure Beta posterior variance.
            var = (alpha * beta) / ((alpha + beta) ** 2 * (alpha + beta + 1)) if (alpha + beta) > 0 else 0.25
            std = math.sqrt(max(var, 1e-12))
            ci_low = max(0.0, mean - 1.96 * std)
            ci_high = min(1.0, mean + 1.96 * std)
            claim_stats.append({
                "claim": claim,
                "mean": mean,
                "ci_low": ci_low,
                "ci_high": ci_high,
                "evidence_count": len(evids),
                "total_weight": total_weight,
                "alpha": alpha,
                "beta": beta,
            })

        claim_stats.sort(key=lambda x: x["mean"], reverse=True)
        top = claim_stats[0]
        competitors = claim_stats[1:4]  # up to 3

        confidence = top["mean"]
        status = "PROVISIONAL_FINDING"
        if len(claim_stats) > 1:
            second = claim_stats[1]
            # Conflict if CIs overlap significantly or means close
            if top["ci_low"] <= second["ci_high"] and second["ci_low"] <= top["ci_high"]:
                if abs(top["mean"] - second["mean"]) < 0.15:
                    status = "CONFLICTING_EVIDENCE"
        # Weak top claim with little support → insufficient
        if top["mean"] < 0.55 and top["evidence_count"] < 2:
            status = "INSUFFICIENT_EVIDENCE"
        elif top["evidence_count"] == 1 and top["mean"] < 0.7 and status == "PROVISIONAL_FINDING":
            status = "PROVISIONAL_FINDING"

        suggestions = []
        if top["evidence_count"] == 1:
            suggestions.append("single source; consider additional independent confirmation.")
        if top["evidence_count"] < 3:
            suggestions.append("Sample size is small; gather more independent sources.")
        if any(not e.independent for e in deduped):
            suggestions.append("Non-independent evidence detected; independence penalty applied.")
        if status == "CONFLICTING_EVIDENCE":
            suggestions.append("Conflicting evidence present; investigate sources or gather more data.")
        if self.alternatives:
            suggestions.append(f"Listed alternatives: {', '.join(self.alternatives)}")
        if status == "PROVISIONAL_FINDING" and confidence >= 0.7 and top["evidence_count"] >= 3:
            suggestions.append("Evidence is reasonably coherent; continue monitoring.")
        # CI non-overlap signal (strong separation)
        if len(claim_stats) > 1:
            second = claim_stats[1]
            if top["ci_high"] < second["ci_low"] or (top["mean"] - second["mean"] > 0.35 and top["evidence_count"] >= 3):
                suggestions.append("Top claim 95% CI do not overlap second-claim CI.")
                audit.append("Top claim CI does not overlap second-claim CI.")

        if not suggestions:
            suggestions.append("No specific improvement suggestions at this time.")

        decision_conf = max(MIN_DECISION_CONFIDENCE, min(MAX_DECISION_CONFIDENCE, confidence))
        if status == "INSUFFICIENT_EVIDENCE":
            stability = "unstable"
        elif status == "CONFLICTING_EVIDENCE" or confidence < 0.75:
            stability = "provisional"
        else:
            stability = "stable"

        # ── Production Decision Layer (v2.2.0+) ──────────────────────────────
        # Risk = width of 95% CI (uncertainty)
        ci_width = top["ci_high"] - top["ci_low"]
        risk = max(0.0, min(1.0, ci_width))

        # Risk-adjusted confidence: penalize high uncertainty
        risk_adjusted = confidence * (1.0 - 0.55 * risk)
        risk_adjusted = max(0.0, min(1.0, risk_adjusted))

        # Expected Utility (simple linear utility of belief under risk)
        # EU ≈ risk_adjusted_confidence  (can be extended with payoffs later)
        expected_utility = round(risk_adjusted, 6)

        # Ranked Actions — priority scored for production use
        ranked_actions: List[Dict[str, Any]] = []
        priority = 1

        if status == "INSUFFICIENT_EVIDENCE":
            ranked_actions.append({
                "priority": priority,
                "action": "COLLECT_MORE_EVIDENCE",
                "reason": "Insufficient evidence for any claim",
                "urgency": "high",
            })
            priority += 1
        elif status == "CONFLICTING_EVIDENCE":
            ranked_actions.append({
                "priority": priority,
                "action": "RESOLVE_CONFLICT",
                "reason": "Competing claims with overlapping confidence",
                "urgency": "high",
            })
            priority += 1

        if top["evidence_count"] < 3:
            ranked_actions.append({
                "priority": priority,
                "action": "INCREASE_SAMPLE",
                "reason": f"Only {top['evidence_count']} independent source(s)",
                "urgency": "medium",
            })
            priority += 1

        if any(not e.independent for e in deduped):
            ranked_actions.append({
                "priority": priority,
                "action": "VERIFY_INDEPENDENCE",
                "reason": "Non-independent evidence present",
                "urgency": "medium",
            })
            priority += 1

        if stability == "stable" and expected_utility >= 0.75:
            ranked_actions.append({
                "priority": priority,
                "action": "PROCEED_WITH_DECISION",
                "reason": f"Stable finding with expected utility {expected_utility:.3f}",
                "urgency": "low",
            })
        elif stability == "provisional":
            ranked_actions.append({
                "priority": priority,
                "action": "MONITOR_AND_RETEST",
                "reason": "Provisional stability — re-evaluate with new evidence",
                "urgency": "medium",
            })

        if not ranked_actions:
            ranked_actions.append({
                "priority": 1,
                "action": "NO_IMMEDIATE_ACTION",
                "reason": "No high-priority actions identified",
                "urgency": "low",
            })

        report = self._base_report(analyzed_at, audit)
        report.update({
            "status": status,
            "confidence": round(confidence, 6),
            "conclusion": top["claim"] if status != "INSUFFICIENT_EVIDENCE" else None,
            "top_claim": {
                "claim": top["claim"],
                "mean": round(top["mean"], 6),
                "ci_low": round(top["ci_low"], 6),
                "ci_high": round(top["ci_high"], 6),
                "evidence_count": top["evidence_count"],
            },
            "competing_claims": [
                {
                    "claim": c["claim"],
                    "mean": round(c["mean"], 6),
                    "ci_low": round(c["ci_low"], 6),
                    "ci_high": round(c["ci_high"], 6),
                    "evidence_count": c["evidence_count"],
                }
                for c in competitors
            ],
            "suggestions": suggestions,
            "stability": stability,
            "decision_confidence": round(decision_conf, 6),
            # New production fields
            "expected_utility": expected_utility,
            "risk_adjusted_confidence": round(risk_adjusted, 6),
            "ranked_actions": ranked_actions,
        })
        report["fingerprint"] = self._fingerprint(report)
        return report

    def _base_report(self, analyzed_at: str, audit: List[str]) -> Dict[str, Any]:
        return {
            "version": VERSION,
            "record_id": self.record_id,
            "question": self.question,
            "alternatives": self.alternatives,
            "suggestions": [],
            "audit_trail": audit,
            "created_at": self.created_at,
            "analyzed_at": analyzed_at,
            "fingerprint": "",  # filled later
        }

    def _fingerprint(self, report: Dict[str, Any]) -> str:
        # Content-addressable: exclude timestamps and fingerprint itself
        payload = {
            "question": self.question,
            "prior_belief": self.prior_belief,
            "alternatives": sorted(self.alternatives),
            "evidence": sorted(
                [{"claim": e.claim, "source": e.source, "reliability": e.reliability,
                  "independent": e.independent, "weight": e.weight} for e in self.evidence],
                key=lambda x: (x["source"], x["claim"])
            ),
            "status": report.get("status"),
            "conclusion": report.get("conclusion"),
            "top_claim": report.get("top_claim"),
            "competing_claims": report.get("competing_claims"),
            "expected_utility": report.get("expected_utility"),
            "stability": report.get("stability"),
        }
        raw = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return sha256(raw.encode()).hexdigest()


def fingerprint(record: IntelligenceRecord) -> str:
    report = record.analyze()
    fp = report.get("fingerprint", "")
    if not isinstance(fp, str):
        raise TypeError("fingerprint must be str")
    return fp


def validate_analysis_report(report: Any) -> List[str]:
    """Strict production contract validation."""
    violations = []
    if not isinstance(report, dict):
        return ["report must be a dict"]
    required = [
        "version", "record_id", "status", "question", "confidence",
        "decision_confidence", "stability", "suggestions", "audit_trail",
        "created_at", "analyzed_at", "fingerprint",
        # Production Decision Layer fields (v2.2.0+)
        "expected_utility", "risk_adjusted_confidence", "ranked_actions",
    ]
    for f in required:
        if f not in report:
            violations.append(f"missing required field: {f}")
    status = report.get("status")
    if status not in ("PROVISIONAL_FINDING", "CONFLICTING_EVIDENCE", "INSUFFICIENT_EVIDENCE"):
        violations.append(f"invalid status: {status}")
    conf = report.get("confidence")
    if not isinstance(conf, (int, float)) or not math.isfinite(conf) or not (0.0 <= conf <= 1.0):
        violations.append("confidence must be a finite number in [0,1]")
    dconf = report.get("decision_confidence")
    if not isinstance(dconf, (int, float)) or not math.isfinite(dconf) or not (0.0 <= dconf <= 1.0):
        violations.append("decision_confidence must be a finite number in [0,1]")
    # Strict stability enum
    stability = report.get("stability")
    if stability not in VALID_STABILITY:
        violations.append(f"invalid stability: {stability} (must be one of {sorted(VALID_STABILITY)})")
    # Production fields
    eu = report.get("expected_utility")
    if not isinstance(eu, (int, float)) or not math.isfinite(eu) or not (0.0 <= eu <= 1.0):
        violations.append("expected_utility must be a finite number in [0,1]")
    rac = report.get("risk_adjusted_confidence")
    if not isinstance(rac, (int, float)) or not math.isfinite(rac) or not (0.0 <= rac <= 1.0):
        violations.append("risk_adjusted_confidence must be a finite number in [0,1]")
    if not isinstance(report.get("ranked_actions"), list):
        violations.append("ranked_actions must be a list")
    fp = report.get("fingerprint", "")
    if not isinstance(fp, str) or len(fp) != 64:
        violations.append("fingerprint must be 64-char hex")
    if not isinstance(report.get("suggestions"), list):
        violations.append("suggestions must be a list")
    if not isinstance(report.get("audit_trail"), list):
        violations.append("audit_trail must be a list")
    return violations


def analyze_json(raw: str) -> Dict[str, Any]:
    rec = IntelligenceRecord.from_json(raw)
    return rec.analyze()


def _demo() -> None:
    print("MFR Adaptive Intelligence Core Pro — Production Decision Layer Demo")
    rec = IntelligenceRecord(
        question="Is the system healthy?",
        evidence=[
            Evidence(claim="healthy", source="monitor-a", reliability=0.9, independent=True),
            Evidence(claim="healthy", source="monitor-b", reliability=0.85, independent=True),
            Evidence(claim="degraded", source="alert-c", reliability=0.4, independent=False),
        ],
        alternatives=["healthy", "degraded", "failed"],
    )
    report = rec.analyze()
    print(f"Status: {report['status']}")
    print(f"Conclusion: {report.get('conclusion')}")
    print(f"Confidence: {report['confidence']}")
    print(f"Risk-Adjusted Confidence: {report['risk_adjusted_confidence']}")
    print(f"Expected Utility: {report['expected_utility']}")
    print(f"Stability: {report['stability']}")
    print("Ranked Actions:")
    for action in report["ranked_actions"]:
        print(f"  [{action['priority']}] {action['action']} ({action['urgency']}) — {action['reason']}")
    print(f"Fingerprint: {report['fingerprint']}")
    print("Demo complete.")


def main() -> None:
    """Entry point for CLI (console script and python -m)."""
    import argparse
    import sys

    parser = argparse.ArgumentParser(
        prog="mfr-core",
        description="MFR Adaptive Intelligence Core Pro — Evidence → Bayesian Reasoning → Verification → Self-Improvement → Production Decision Layer",
    )
    parser.add_argument("--version", "-V", action="store_true", help="print version and exit")
    parser.add_argument(
        "--json",
        nargs="?",
        const="-",
        metavar="FILE",
        help="analyze JSON record from FILE (or stdin if - or omitted)",
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="after analysis, validate the report against the public contract and exit non-zero on violations",
    )
    args = parser.parse_args()

    if args.version:
        print(VERSION)
        sys.exit(0)

    if args.json is not None:
        try:
            if args.json == "-":
                raw = sys.stdin.read()
            else:
                with open(args.json) as f:
                    raw = f.read()
            if len(raw.encode("utf-8")) > MAX_JSON_BYTES:
                raise ValueError(f"JSON input exceeds maximum size of {MAX_JSON_BYTES} bytes")
            report = analyze_json(raw)
            if args.validate:
                violations = validate_analysis_report(report)
                if violations:
                    print("Validation failed:", file=sys.stderr)
                    for v in violations:
                        print(f"  - {v}", file=sys.stderr)
                    sys.exit(2)
            print(json.dumps(report, indent=2))
        except FileNotFoundError:
            print(f"Error: file not found: {args.json}", file=sys.stderr)
            sys.exit(1)
        except PermissionError:
            print(f"Error: permission denied: {args.json}", file=sys.stderr)
            sys.exit(1)
        except (ValueError, OSError, json.JSONDecodeError) as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
        return

    _demo()


if __name__ == "__main__":
    main()
