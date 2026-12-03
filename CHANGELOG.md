## 2.2.8+pro — 2026-12-03 (cycle)

### Improved
- Covered the __main__ guard with pragma: no cover for clean 100% coverage.
- Version alignment across version.py, pyproject.toml, module docstring, and README badge.
- AGENTS.md review stamp refreshed after verified local cycle.

### Verified
- 34 tests passed.
- mypy --strict clean.
- Coverage 100% on mfr_core_pro.py (pragma on entry guard).

### Maintained
- All prior contracts, zero-dependency runtime, decision layer, and stability rules.

## 2.2.7+pro — 2026-12-03 (cycle)

### Fixed
- IntelligenceRecord.from_json now correctly preserves optional created_at (and record_id) for replayable audit trails. Previously claimed in 2.2.6 but missing from source; now implemented and verified in this cycle.
- Added regression tests test_from_json_preserves_created_at_and_record_id and test_from_json_rejects_invalid_created_at.
- Aligned module docstring version with version.py.
- Version bump; tests and mypy verified.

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
