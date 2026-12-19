# MFR Adaptive Intelligence Core Pro

[![Version](https://img.shields.io/badge/version-2.2.27%2Bpro-green)](https://github.com/mfathialrahman-crypto/MFR-Adaptive-Intelligence-Core-Pro/blob/main/version.py)
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests](https://github.com/mfathialrahman-crypto/MFR-Adaptive-Intelligence-Core-Pro/actions/workflows/run-demo.yml/badge.svg)](https://github.com/mfathialrahman-crypto/MFR-Adaptive-Intelligence-Core-Pro/actions/workflows/run-demo.yml)

**Current version:** `2.2.27+pro` (see `version.py`)

Transparent, zero-dependency public MIT package that implements the evidence → Bayesian reasoning → verification → self-improvement → production decision layer of the FathiMind ecosystem.

## Quick start

```bash
pip install -e .
mfr-core --version
mfr-core --demo
mfr-core sample_record.json
```

## Architecture

```
Evidence → Beta prior update (independence penalty) → Confidence + CI → Stability label → Expected Utility / Risk-Adjusted Confidence → Ranked Actions → Fingerprinted report
```

## Public contract

- Output schema: `schemas/analysis.schema.json`
- Required fields always present (additive fields allowed)
- Deterministic fingerprint over question + claims + confidence + version
- Strict input validation (size, types, ISO timestamps)

## Development

```bash
pip install -e ".[dev]"
pytest --cov=mfr_core_pro --cov-fail-under=85
mypy --strict mfr_core_pro.py version.py
```

See `AGENTS.md` for the engineering constitution.
