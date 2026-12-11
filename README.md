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

## Side-Effect Ledger

Optional zero-dependency module implementing RFC-0003 state machine and UNKNOWN recovery.

```python
from side_effect_ledger import SideEffectLedger
led = SideEffectLedger()
entry = led.propose("send_message", "channel:ops", {"text": "hi"})
```

## Development

```bash
python -m pytest -v --cov=mfr_core_pro --cov=side_effect_ledger --cov-fail-under=85
mypy --strict mfr_core_pro.py side_effect_ledger.py version.py
```

See `AGENTS.md` for the engineering constitution.
