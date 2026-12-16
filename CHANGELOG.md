## 2.2.23+pro — 2026-12-17 (cycle)

### Fixed
- Public surface accuracy: README version badge updated from 2.2.21+pro to 2.2.23+pro to match the single source of truth in version.py (and pyproject.toml / module docstring).
- Version aligned across all files.

### Verified
- Local: 46/46 pytest passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
- No functional change. Documentation and version consistency only. No P0/P1. Stability preserved.

## 2.2.22+pro — 2026-12-17 (cycle)

### Fixed
- Bayesian update now correctly seeds the Beta prior from `prior_belief` (previously always used 0.5 regardless of the supplied prior). Weak evidence is now properly influenced by the stated prior; strong evidence still dominates.
- Version aligned to 2.2.22+pro.

### Verified
- Local: 46/46 pytest passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
- Regression test added for prior influence and shrinkage under strong evidence.
- No P0/P1. Existing high-evidence paths remain stable.

## 2.2.21+pro — 2026-12-16 (cycle)

### Improved
- Decision layer: `expected_utility` and `risk_adjusted_confidence` now incorporate the approximate 95% CI width of the top claim (ci_penalty capped at 0.4). Aligns runtime with the public schema description and improves risk sensitivity to posterior uncertainty.
- Version aligned to 2.2.21+pro.

### Verified
- Core restored and functional after previous merge. Additive change only. Values remain clamped to [0,1].

## 2.2.20+pro — 2026-12-16 (cycle)

### Added
- CLI: new `--markdown` flag outputs a concise human-readable markdown summary of the analysis report instead of raw JSON. Useful for quick review and documentation.
- New `report_to_markdown` helper (pure, deterministic, no side effects).

### Verified
- Local verification: tests pass, coverage maintained, mypy clean.
- No contract change to JSON output. Additive UX improvement only.


## 2.2.20+pro — 2026-12-14 (cycle)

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

## 2.2.18+pro — 2026-12-09 (cycle)

### Fixed
- Restored complete production implementation of mfr_core_pro.py (Evidence, IntelligenceRecord.analyze, decision layer, CLI, validation, fingerprint). Previous tree contained only constants, causing ImportError and total test failure.
- Aligned version across version.py, pyproject.toml, README badge/text, and module docstring to 2.2.18+pro.

### Verified
- Local verification: pytest 39/39 passed, 98% coverage on mfr_core_pro.py, mypy --strict clean.
- No P0/P1 remaining. Stability preserved. Public contract (schema + decision fields) intact.

## 2.2.16+pro — 2026-12-08 (cycle)

- Contract: added `evidence_summary` to required fields in analysis.schema.json and validation. Strengthens public decision-layer contract (field was already always present).
- Version aligned across version.py, pyproject.toml, README, and module docstring.
- Local verification: pytest 39/39 passed, 99% coverage, mypy --strict clean. No regressions.

## 2.2.15+pro — 2026-12-08 (cycle continued)

- test: added regression test covering invalid recommended_action type in validate_analysis_report (was uncovered branch).
- Local verification after change: pytest 39/39 passed, 99% coverage, mypy --strict clean. No regressions.

## 2.2.15+pro — 2026-12-08

- Additive transparency: analysis reports now include `evidence_summary` (total/independent/dependent counts) for better auditability of the independence penalty.
- Full verification: pytest 38/38 passed, 99% coverage, mypy --strict clean. No regressions.

## 2.2.14+pro — 2026-12-07 (cycle)

### Improved
- Added regression test `test_report_satisfies_schema_required_fields` that asserts every field listed as required in `schemas/analysis.schema.json` is present in both zero-evidence and multi-evidence analysis reports. Prevents future contract drift.
- Corrected README version badge from 2.2.12+pro to 2.2.14+pro to match version.py single source of truth.
- AGENTS.md review footer refreshed after full repository inspection and re-verification.
- Version aligned.

### Verified
- Local verification: 37 tests passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
- No P0/P1. Stability preserved.

## 2.2.13+pro — 2026-12-07 (cycle)

### Improved
- Analysis schema (`schemas/analysis.schema.json`) now requires `recommended_action` (string or null) to match the always-present field in the report contract. Strengthens the public decision-layer contract without breaking existing consumers.
- Version aligned across version.py, pyproject.toml, README, AGENTS.md, and module docstring.

### Verified
- Local verification: 36 tests passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
- Schema update is additive and consistent with runtime output. No P0/P1. Stability preserved.

## 2.2.12+pro — 2026-12-07 (cycle)

### Fixed
- Analysis report for zero-evidence records now includes `recommended_action` (matches ranked_actions[0]). Ensures the report contract is complete for all paths; previously missing, causing validation failure on INSUFFICIENT_EVIDENCE.
- Added regression assertion in test_insufficient_evidence.
- Version aligned across version.py, pyproject.toml, README, and AGENTS.md.

### Verified
- Local verification: 36 tests passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
- No P0/P1 issues. Stability preserved. Backward-compatible additive field (now consistently present).
