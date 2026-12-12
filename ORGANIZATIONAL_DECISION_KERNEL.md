# Organizational Decision Kernel — FathiMind / Core Pro

**Role:** This is the strongest decision-control surface currently available for managing the FathiMind organization and its public/private engines.

It does **not** claim to be a general superintelligence or to outperform every external system.  
It claims only what the code and tests demonstrate: transparent, evidence-bound, risk-adjusted decisions with replayable audit trails.

## Mission of this kernel

Convert organizational questions into ranked, confidence-gated actions that:

1. Refuse strong recommendations at low confidence.
2. Prefer independent evidence.
3. Produce expected utility and risk-adjusted confidence.
4. Leave a fingerprint + audit trail for every decision.
5. Keep layers separate (measure → verify → reason → evolve).

## Operating rules (non-negotiable)

| Rule | Enforcement |
|------|-------------|
| No strong action below decision confidence floor | Core clamps and status codes |
| Independent evidence preferred | Independence penalty applied |
| Every decision must be replayable | `fingerprint` + `audit_trail` + `record_id` |
| Public claims must match tests | CI + schema + coverage gate |
| Private engines stay private | Public surface = Core Pro only |

## Decision flow (organizational use)

```
Organizational question
        ↓
Evidence pack (claim, source, reliability, independent, weight)
        ↓
IntelligenceRecord.analyze()
        ↓
Status ∈ {PROVISIONAL_FINDING, CONFLICTING_EVIDENCE, INSUFFICIENT_EVIDENCE}
        ↓
Stability ∈ {stable, provisional, unstable}
        ↓
ranked_actions + recommended_action + risk-adjusted confidence
        ↓
Human or auto-serve gate (confidence + freshness + policy)
        ↓
Execute only if gate clears; otherwise collect more independent evidence
```

## What this kernel optimizes for the organization

- **Stability first** — no silent breakage of working systems.
- **Security second** — no secrets in public surface, fail closed on uncertain state.
- **Functional correctness** — tests and schema are the contract.
- **Efficiency** — ranked actions by expected utility under risk.
- **Auditability** — every material decision is a trace, not a slogan.

## What this kernel does **not** do

- Invent facts or market outcomes.
- Replace human legal, financial, or safety responsibility.
- Guarantee revenue or competitive dominance.
- Auto-merge high-risk changes to main without review.

## Minimum viable operating loop (daily)

1. Define one organizational question (max 1–2 per cycle).
2. Attach only real evidence (tests, CI runs, metrics, logs, contracts).
3. Run `python mfr_core_pro.py record.json --validate`.
4. Accept `recommended_action` only if status is `PROVISIONAL_FINDING` and stability is `stable` (or explicit provisional policy).
5. Record the fingerprint in the ops log.
6. If `INSUFFICIENT_EVIDENCE` or `CONFLICTING_EVIDENCE` → stop and gather independent evidence.

## Competitive posture (honest)

This kernel competes on:

- Transparency of the decision contract
- Determinism and zero runtime dependencies on the public core
- Explicit confidence and risk fields
- Continuous verified improvement of the same surface

It does not compete by advertising capabilities the tests do not support.

## Version alignment

Kernel documentation must stay synchronized with:

- `version.py` (single source of truth)
- `schemas/analysis.schema.json`
- CI matrix results
- `AGENTS.md` constitution

Last aligned to Core Pro **2.2.18+pro**.

---

*This file is the operational mind surface for the organization. Improve the code and the tests; do not inflate the claims.*
