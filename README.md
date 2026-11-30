# MFR Adaptive Intelligence Core Pro

Zero-dependency public Bayesian evidence engine for the FathiMind ecosystem.

**Evidence → Bayesian update → Verification → Ranked actions → Replayable audit trail.**

Version: `2.2.2+pro` (see `version.py`)

## One-command demo

```bash
python mfr_core_pro.py
```

Or after install:

```bash
mfr-core --version
mfr-core -i sample_record.json --json
```

## Install (editable, with tests)

```bash
pip install -e ".[dev]"
pytest -v --cov=mfr_core_pro --cov-fail-under=90
```

## Contract

Output of `IntelligenceRecord.analyze()` matches `schemas/analysis.schema.json`.

Required fields always present: version, record_id, status, question, confidence, decision_confidence, stability, suggestions, audit_trail, created_at, analyzed_at, fingerprint, expected_utility, risk_adjusted_confidence, ranked_actions.

Status values: `PROVISIONAL_FINDING` | `CONFLICTING_EVIDENCE` | `INSUFFICIENT_EVIDENCE`.

## Doctrine

1. No strong claim at low confidence.
2. Independence is enforced where possible.
3. Every decision leaves a replayable trace.
4. Provisional findings only.
5. Zero runtime dependencies (Python stdlib only).

## License

MIT
