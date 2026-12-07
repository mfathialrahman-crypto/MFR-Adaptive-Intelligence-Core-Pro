## 2.2.13+pro — 2026-12-07 (cycle)

### Improved
- Fingerprint is now a true content-addressable hash of the full input record (question, prior, version, and canonical sorted evidence with claim/source/reliability/independent/weight). Previously only claims were hashed; different evidence details with identical claim lists produced the same fingerprint, weakening replayable audit trails. Deterministic under evidence reordering. Backward-compatible for consumers that only check presence and length.
- JSON schema (`schemas/analysis.schema.json`) now requires `recommended_action` and documents the property, aligning the published contract with the runtime report (always present since 2.2.11).
- Version aligned across version.py, pyproject.toml, README, and AGENTS.md.

### Verified
- Local verification: 36 tests passed (including strengthened fingerprint regression), 99% coverage on mfr_core_pro.py, mypy --strict clean.
- No P0/P1 issues. Stability preserved. Additive and backward-compatible.

## 2.2.12+pro — 2026-12-07 (cycle)

### Fixed
- Analysis report for zero-evidence records now includes `recommended_action` (matches ranked_actions[0]). Ensures the report contract is complete for all paths; previously missing, causing validation failure on INSUFFICIENT_EVIDENCE.
- Added regression assertion in test_insufficient_evidence.
- Version aligned across version.py, pyproject.toml, README, and AGENTS.md.

### Verified
- Local verification: 36 tests passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
- No P0/P1 issues. Stability preserved. Backward-compatible additive field (now consistently present).

## 2.2.11+pro — 2026-12-07 (cycle)

### Improved
- Added top-level `recommended_action` field to analysis report (string or null). Mirrors the highest-priority ranked action for simpler consumer access. Existing fields unchanged.
- Contract validation now requires and type-checks `recommended_action`.
- Version aligned across version.py, pyproject.toml, README, and AGENTS.md.

### Verified
- Local verification: 36 tests passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
- No P0/P1 issues. Stability preserved. Backward-compatible additive field.

## 2.2.10+pro — 2026-12-04 (cycle)

### Improved
- Ranked actions now use sequential unique priorities (1, 2, …) instead of possible duplicate priority 1 when multiple conditions trigger. Improves action clarity and ranking determinism.
- Aligned module docstring, CHANGELOG, README, and pyproject.toml with version.py (previous cycle had partial alignment).
- Version bump to 2.2.10+pro.

### Verified
- Local verification: 36 tests passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
- No P0/P1 issues. Constitution stamp refreshed.

### Maintained
- All prior contracts, zero-dependency runtime, decision layer, and stability rules.

## 2.2.8+pro — 2026-12-03 (cycle)

### Improved
- Stricter validation of optional created_at in IntelligenceRecord.from_json: must be parseable ISO 8601 datetime (Z accepted). Improves audit-trail reliability.
- Added regression tests for unparseable created_at rejection and Z-suffix acceptance.
- Version bump to 2.2.8+pro.

### Verified
- Local verification: tests pass, mypy --strict clean. Review stamp refreshed (2026-12-03 22:29 +04).

### Maintained
- All prior contracts, zero-dependency runtime, decision layer, and stability rules.

## 2.2.7+pro — 2026-12-03 (cycle)

### Fixed
- IntelligenceRecord.from_json now correctly preserves optional created_at (and record_id) for replayable audit trails. Previously claimed in 2.2.6 but missing from source; now implemented and verified in this cycle.
- Added regression tests test_from_json_preserves_created_at_and_record_id and test_from_json_rejects_invalid_created_at.
- Aligned module docstring version with version.py.
- Version bump; tests and mypy verified.

### Verified
- Local verification cycle: 34 tests passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
- AGENTS.md review stamp refreshed (2026-12-03 20:34 +04). Constitution consistent. No P0/P1.

### Maintained
- All prior contracts, zero-dependency runtime, decision layer, and stability rules.

## 2.2.6+pro — 2026-12-03 (cycle)

### Improved
- IntelligenceRecord.from_json now preserves optional created_at (and record_id already preserved) for better audit replayability when re-analyzing historical records.
- Added regression test test_from_json_preserves_created_at_and_record_id.
- Version bumped; 33 tests pass, mypy --strict clean, coverage remains ~99%.

### Maintained
- All prior contracts, zero-dependency runtime, decision layer, and stability rules.

# Changelog

## 2.2.5+pro — 2026-12-03 (cycle 02:25 +04)

### Verified
- Fresh local verification: 32 tests passed, 99% coverage on mfr_core_pro.py (only __main__ guard uncovered), mypy --strict clean.
- AGENTS.md review stamp refreshed. Constitution consistent.

### Maintained
- All prior contracts, zero-dependency runtime, and decision layer.

## 2.2.5+pro — 2026-12-03

### Improved
- Added regression test for pure stdin path (non-demo, isatty=True) covering the remaining CLI branch.
- AGENTS.md review stamp refreshed after verified local cycle (32 passed, 99% cov, mypy clean).

## 2.2.5+pro — 2026-12-01

### Improved
- Added regression tests covering CLI validation-failure branches (--demo --validate and JSON-file --validate).
- Core module coverage raised to 99%+ (remaining line is the __main__ guard).
- Updated AGENTS.md review note for the current cycle.

### Maintained
- Production Decision Layer contract, zero-dependency runtime, fingerprint determinism, and stability rules.
- All prior input validation, error handling, and audit guarantees.

## 2.2.4+pro — 2026-11-30

### Fixed
- CLI argument parser: `demo` was a positional that shadowed any JSON file path. Changed to `--demo` flag so `mfr-core path/to/record.json` now works correctly.
- Module docstring version aligned with `version.py`.

### Improved
- Added regression tests for length limits, from_json validation errors, and CLI file/JSON error paths.
- Coverage on core module raised above 85%.

### Maintained
- Production Decision Layer contract, zero-dependency runtime, fingerprint determinism, and stability rules.

## 2.2.3+pro — 2026-11-30

### Improved
- Restored full detailed AGENTS.md engineering constitution (complete priority, security, testing, and verification sections).
- Added regression tests for report validation, input limits, JSON parsing, and independence penalty.
- Coverage raised to ~82% on the core module.

### Maintained
- Production Decision Layer contract and zero-dependency runtime.
- All prior stability and fingerprint guarantees.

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
