# Changelog
## [2.1.84+pro] - 2026-11-29

### Added
- Finite-number checks for confidence and decision_confidence in validate_analysis_report (contract reliability).
- Regression test covering non-finite values in report validation.
- Demo path coverage via main() call in tests.

### Verified
- 38 tests passed. 99%+ coverage. mypy --strict clean. No functional change to valid analysis paths.

## [2.1.83+pro] - 2026-11-29

### Added
- Reject non-finite numbers (NaN, ±Inf) for reliability, weight, and prior_belief (reliability / input validation).
- Regression test covering NaN/Inf paths in constructors and from_json.

### Verified
- 37 tests passed. 99% coverage. mypy --strict clean. No functional change to valid analysis paths.

## [2.1.82+pro] - 2026-11-29

### Added
- CLI JSON input size limit (1 MiB) to reject oversized payloads early (reliability / resource protection).
- Regression test covering the oversized-input path.

### Verified
- 36 tests passed. 99% coverage. mypy --strict clean. No functional change to valid analysis paths.

## [2.1.81+pro] - 2026-11-29

### Added
- Regression test for CLI `--json` PermissionError path (covers error handler).
- Coverage raised to 99% (verified locally; remaining uncovered are structural return and `if __name__`).

### Verified
- 35 tests passed. mypy --strict clean. No functional change to valid analysis paths.


## [2.1.80+pro] - 2026-11-28

### Added
- Four regression tests covering Evidence ValueError re-raise in from_json, suggestions fallback path, fingerprint TypeError guard, and CLI --validate failure exit.
- Coverage raised to 99% (verified locally).

### Changed
- AGENTS.md cycle note updated after verified test expansion.

### Verified
- 34 tests passed. mypy --strict clean. No functional change to valid analysis paths.

## [2.1.79+pro] - 2026-11-28

### Changed
- AGENTS.md cycle note updated after full inspection and local verification (30 tests, 96% coverage confirmed).

## [2.1.79+pro] - 2026-11-27

### Added
- Expanded regression tests (30 total) covering prior_belief type, evidence field validation, CI non-overlap, stable status, and demo path.
- Coverage raised to 96%.

### Changed
- AGENTS.md cycle note updated.

## [2.1.78+pro] - 2026-11-26

### Added
- CLI `--validate` flag: after `--json` analysis, runs pure-Python contract validation and exits 2 on violations. Strengthens public reproducibility of the decision-contract fields without changing analysis results.

### Verified
- 23 tests pass. Coverage ≥90%. mypy --strict clean. No functional change to valid analysis paths.

## [2.1.77+pro] - 2026-11-26

### Fixed
- Restored complete AGENTS.md Project Engineering Constitution (was placeholder).
- Expanded test suite with regression coverage for analysis paths (deduplication, conflict, insufficient evidence, suggestions, stability), fingerprint determinism, from_json round-trip, validate_analysis_report, and CLI (version, --json file/stdin, error paths).
- Coverage restored to ≥90% (verified 91% locally) so the CI gate passes again.

### Verified
- 18 tests pass.
- No functional change to valid analysis behavior.
- Version alignment (version.py == pyproject.toml) preserved.
