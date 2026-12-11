# MFR Adaptive Intelligence Core Pro

[![Tests](https://github.com/mfathialrahman-crypto/MFR-Adaptive-Intelligence-Core-Pro/actions/workflows/run-demo.yml/badge.svg)](https://github.com/mfathialrahman-crypto/MFR-Adaptive-Intelligence-Core-Pro/actions/workflows/run-demo.yml)
[![Python](https://img.shields.io/badge/python-3.10%E2%80%933.13-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Version](https://img.shields.io/badge/version-2.2.19%2Bpro-green)](https://github.com/mfathialrahman-crypto/MFR-Adaptive-Intelligence-Core-Pro/blob/main/version.py)

**Evidence → Bayesian Reasoning → Verification → Self-Improvement**

Transparent adaptive intelligence core of the FathiMind ecosystem.  
Zero-dependency public MIT package. Deterministic, auditable, and evidence-first.

**Current version:** `2.2.19+pro` (see `version.py`)

## Architecture (public decision layer)

```mermaid
flowchart LR
    A[Evidence items<br/>claim + reliability + independence] --> B[Beta posterior<br/>per claim]
    B --> C[Top claim + CI]
    C --> D[Stability + status]
    D --> E[Decision layer<br/>EU · risk-adjusted · ranked actions]
    E --> F[Audit trail + fingerprint]
```

Layers stay separate: this core measures and verifies evidence; it does not invent facts.

## Doctrine

- No strong recommendation at low confidence.
- Every decision is a replayable trace (fingerprint + full audit trail).
- Public surface is accurate, tested, and competitive. No performance or security claims beyond what the tests demonstrate.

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

## Reference: Side-Effect Ledger

A pure-Python reference implementation of the FathiMind RFC-0003 externally verified side-effect ledger is included (`side_effect_ledger.py`). It enforces the state machine, idempotency, approval binding, and UNKNOWN recovery. See tests in `test_side_effect_ledger.py`.
