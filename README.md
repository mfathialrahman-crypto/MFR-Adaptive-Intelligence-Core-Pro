# MFR Adaptive Intelligence Core Pro

[![Tests](https://github.com/mfathialrahman-crypto/MFR-Adaptive-Intelligence-Core-Pro/actions/workflows/run-demo.yml/badge.svg)](https://github.com/mfathialrahman-crypto/MFR-Adaptive-Intelligence-Core-Pro/actions/workflows/run-demo.yml)
[![Python](https://img.shields.io/badge/python-3.10%E2%80%933.13-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Version](https://img.shields.io/badge/version-2.2.10%2Bpro-green)](https://github.com/mfathialrahman-crypto/MFR-Adaptive-Intelligence-Core-Pro/blob/main/version.py)

**Evidence → Bayesian Reasoning → Verification → Self-Improvement**

Transparent adaptive intelligence core of the FathiMind ecosystem.  
Zero-dependency public MIT package. Deterministic, auditable, and evidence-first.

**Current version:** `2.2.11+pro` (see `version.py`)

## Doctrine

- No strong recommendation at low confidence.
- Every decision is a replayable trace (fingerprint + full audit trail).
- Layers stay separate: this core measures and verifies evidence; it does not invent facts.
- Public surface is accurate, tested, and competitive. No performance or security claims beyond what the tests demonstrate.


## Mathematical Model (zero-dependency)

Each claim is updated with a Beta-Binomial conjugate prior:

- Prior: Beta(α₀, β₀) where α₀ = PRIOR_STRENGTH × prior_belief, β₀ = PRIOR_STRENGTH × (1 − prior_belief), PRIOR_STRENGTH = 2.0.
- For each evidence item: effective weight w = weight × reliability × (INDEPENDENCE_PENALTY if not independent else 1).
- Update: α ← α + w × reliability, β ← β + w × (1 − reliability).
- Posterior mean = α / (α + β).
- Approximate 95% CI via normal approximation of the Beta variance (documented limitation; no scipy).
- Conflict is declared when the top two claims have overlapping approximate CIs (overlap > 0.05) or a small mean difference, improving robustness over a pure absolute threshold.
- Evidence strength: posterior_log_odds = log(α / β), effective_evidence = α + β − PRIOR_STRENGTH.

All outputs remain fully deterministic and fingerprintable for replay.

## Install

```bash
pip install -e ".[dev]"
```

## CLI

```bash
mfr-core --version
mfr-core --help
mfr-core --demo
python mfr_core_pro.py
```

## Development

```bash
python -m pytest test_mfr_core_pro.py -v --cov=mfr_core_pro --cov-fail-under=85
mypy --strict mfr_core_pro.py version.py
```

See `AGENTS.md` for the engineering constitution.
