# Changelog

## 2.2.3+pro — 2026-11-30

### Improved
- CLI: `python mfr_core_pro.py` (no arguments) now reliably runs the built-in demo in both interactive terminals and CI. Piped JSON on stdin is still processed when present.
- Added regression tests for JSON validation errors, independence penalty, and CLI file input.
- AGENTS.md refreshed to the current engineering constitution.

### Maintained
- Production Decision Layer contract, zero runtime dependencies, and stability enum unchanged.

## 2.2.2+pro — 2026-11-30

### Fixed
- Restored complete `mfr_core_pro.py`, tests, README, AGENTS.md, SECURITY.md after accidental empty-file commits on main.
- Verified unit tests pass; decision-layer contract intact.

### Maintained
- Production Decision Layer: expected_utility, risk_adjusted_confidence, ranked_actions with urgency.
- Zero third-party runtime dependencies (stdlib only).
- Strict stability enum and report validation.

## 2.2.1+pro
- Restore and decision-layer regression coverage.

## 2.2.0+pro
- Production Decision Layer: Expected Utility, Risk-Adjusted Confidence, Ranked Actions, Strict Stability Contract.
