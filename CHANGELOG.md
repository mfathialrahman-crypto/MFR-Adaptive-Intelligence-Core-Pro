## 2.2.20+pro — 2026-12-16 (cycle)

### Improved
- Decision layer now incorporates the approximate 95% CI width of the top claim into expected_utility and risk_adjusted_confidence (capped penalty). Aligns runtime with schema description and improves risk sensitivity to posterior uncertainty.
- Added regression test test_ci_width_influences_expected_utility.
- Version aligned across version.py, pyproject.toml, and module docstring.

### Verified
- Local verification: 44/44 pytest passed, mypy --strict clean.
- No P0/P1. Stability preserved. Public contract strengthened without breaking consumers.

## 2.2.19+pro — 2026-12-14 (cycle)

### Fixed
- Schema contract: aligned `schemas/analysis.schema.json` `ranked_actions` items to the actual runtime shape (`action`, `utility`, `risk`) produced by the decision layer. Previous schema required `priority`/`reason`/`urgency` which the implementation never emitted, creating public contract drift.
- Version aligned across version.py, pyproject.toml, README, and module docstring.

### Verified
- Local verification: 43/43 pytest passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
- No P0/P1. Stability preserved. Public contract now matches implementation.

## 2.2.18+pro — 2026-12-13 (cycle)

### Improved
- Tests: added coverage for empty non-TTY stdin CLI path, invalid stability in validate_analysis_report, and direct empty/whitespace rejection in _validate_iso8601 helper.
- Coverage raised from 98% to 99% (only the standard `if __name__ == "__main__"` guard remains uncovered).
- Strengthens regression safety for CLI and validation edge cases without changing runtime behavior.

### Verified
- Local verification: 43/43 pytest passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
- No P0/P1. Stability preserved. Public contract intact.

## 2.2.18+pro — 2026-12-12 (cycle)

### Improved
- CLI: interactive TTY with no file and no piped input now prints guidance + help and exits 1 instead of hanging on stdin. Safer for direct invocation.
- Added regression test for the TTY no-input path. Adjusted existing TTY test to match non-hanging behavior.

### Verified
- Local verification: 40/40 pytest passed, 98% coverage on mfr_core_pro.py, mypy --strict clean.
- No P0/P1. Stability preserved. Public contract intact.
