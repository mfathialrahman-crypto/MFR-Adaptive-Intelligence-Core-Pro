# Changelog

## [2.2.2+pro] - 2026-11-30

### Added
- Restored core implementation (`mfr_core_pro.py`) after empty-file incident.
- Full unit test suite (`test_mfr_core_pro.py`) covering insufficient evidence, provisional findings, CLI, schema required fields, and edge cases.
- README, SECURITY.md, and AGENTS.md populated.
- Bayesian update with independence weighting, expected utility, risk-adjusted confidence, ranked actions, and SHA-256 fingerprint.
- CLI (`mfr-core`) with `--version`, `--help`, `--json`, and demo mode.

### Changed
- Version remains 2.2.2+pro (aligned with `version.py` and `pyproject.toml`).

### Security
- Zero-dependency; no secrets; input validation on reliability/weight/prior.
