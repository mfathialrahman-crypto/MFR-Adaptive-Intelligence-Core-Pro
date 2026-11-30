# MFR Adaptive Intelligence Core Pro

**v2.2.2+pro** — Evidence → Bayesian Reasoning → Verification → Self-Improvement.

Transparent adaptive intelligence core of the FathiMind ecosystem. Zero-dependency public MIT package.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Tests](https://github.com/mfathialrahman-crypto/MFR-Adaptive-Intelligence-Core-Pro/actions/workflows/run-demo.yml/badge.svg)](https://github.com/mfathialrahman-crypto/MFR-Adaptive-Intelligence-Core-Pro/actions/workflows/run-demo.yml)

## Doctrine

1. No strong claim at low confidence.
2. Independence is enforced.
3. Every decision leaves a replayable trace.
4. The system must suggest its own next improvement.
5. Provisional findings only.

## Quick start

```bash
pip install -e ".[dev]"
mfr-core --version
mfr-core --help
python mfr_core_pro.py --pretty
python -m pytest test_mfr_core_pro.py -v --cov=mfr_core_pro --cov-fail-under=90
```

## Architecture

```
Evidence (claim, source, reliability, independent, weight)
        ↓
IntelligenceRecord.analyze()
        ↓
Sequential Bayesian-style update + claim scoring
        ↓
Status (PROVISIONAL_FINDING | CONFLICTING_EVIDENCE | INSUFFICIENT_EVIDENCE)
+ confidence, decision_confidence, stability
+ ranked_actions (urgency-scored), suggestions, audit_trail
+ fingerprint (SHA-256 of canonical inputs)
```

Output conforms to `schemas/analysis.schema.json`.

## Usage

```python
from mfr_core_pro import IntelligenceRecord, Evidence

record = IntelligenceRecord(
    question="Is the system reliable?",
    prior_belief=0.5,
    evidence=[
        Evidence("Yes", "pytest", 0.95, independent=True),
        Evidence("Yes", "CI", 0.92, independent=True),
    ],
)
report = record.analyze()
print(report["status"], report["confidence"], report["ranked_actions"])
```

Or load `sample_record.json`:

```bash
mfr-core --json sample_record.json --pretty
```

## Testing & quality

- Matrix: Python 3.10–3.13
- Coverage gate ≥ 90%
- `mypy --strict` clean
- Version alignment check (version.py ↔ pyproject.toml)

## License

MIT — see [LICENSE](LICENSE).
