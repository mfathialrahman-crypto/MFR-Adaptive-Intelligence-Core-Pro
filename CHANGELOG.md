# Changelog

## [2.2.2+pro] — 2026-11-30

### Added
- Full `mfr_core_pro.py` Bayesian evidence engine (zero-dependency).
- `IntelligenceRecord.analyze()` producing schema-compliant reports.
- Urgency-scored ranked actions (sorted by urgency then sequential priority).
- Deterministic SHA-256 fingerprint of canonical inputs.
- CLI (`mfr-core --version`, `--help`, `--json`, `--pretty`).
- Comprehensive tests (≥97% coverage).
- README, SECURITY.md, AGENTS.md constitution.

### Fixed
- Restored core module, tests, and documentation that were empty (causing CI failure).

### Notes
- Status enum: PROVISIONAL_FINDING / CONFLICTING_EVIDENCE / INSUFFICIENT_EVIDENCE.
- Decision confidence clamped to [0.15, 0.95].
- Empty evidence always emits COLLECT_MORE_EVIDENCE.
