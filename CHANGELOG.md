# Changelog

All notable changes to MFR Adaptive Intelligence Core Pro are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) with a `+pro` build metadata suffix for the public MIT package.

## [2.2.28+pro] - 2026-12-23

### Improved
- Credible intervals now use a pure-stdlib Beta quantile (binary search on continued-fraction incomplete beta) instead of the previous variance approximation. Produces tighter, better-calibrated 95% central credible intervals for decision use.
- `top_claim` now includes additive `posterior_alpha` and `posterior_beta` for full auditability of the Beta posterior (schema allows additional properties).
- Zero-dependency preserved. All existing contracts, tests, and mypy --strict remain green.

### Verified
- 53 tests pass (52 prior + 1 new regression).
- Coverage 98% on `mfr_core_pro.py`.
- mypy --strict clean.
- Versions aligned across `version.py`, `pyproject.toml`, and README.
