# Changelog

## 2.2.5+pro — 2026-12-01

### Added
- `IntelligenceRecord.add_evidence(evidence)` for incremental, validated evidence append with limit enforcement.
- Explicit `ci_method` field in analysis reports (`"normal_approx"` when evidence present, `null` otherwise) for audit transparency.

### Improved
- Regression tests for incremental updates and CI method presence.
- Coverage maintained above 90%.

### Maintained
- Production Decision Layer contract, zero-dependency runtime, fingerprint determinism, and stability rules.

## 2.2.4+pro — 2026-11-30

### Fixed
- CLI argument parser: `demo` was a positional that shadowed any JSON file path. Changed to `--demo` flag so `mfr-core path/to/record.json` now works correctly.
- Module docstring version aligned with `version.py`.

### Improved
- Added regression tests for length limits, from_json validation errors, and CLI file/JSON error paths.
- Coverage on core module raised above 85%.

### Maintained
- Production Decision Layer contract, zero-dependency runtime, fingerprint determinism, and stability rules.
