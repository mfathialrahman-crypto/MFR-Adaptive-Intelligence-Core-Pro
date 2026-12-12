## 2.2.19+pro — 2026-12-12

### Improved
- Coverage of remaining validation and CLI edge paths: empty/whitespace `created_at`, invalid stability in report contract, and non-TTY empty stdin (clear exit instead of silent failure).
- Added regression test for the Organizational Decision Kernel sample (`sample_org_decision.json`): asserts PROVISIONAL_FINDING, stable, high decision confidence, independent-evidence preference, fingerprint, and schema compliance.
- Version aligned to 2.2.19+pro.

### Verified
- Local: 44/44 pytest passed, 99% coverage, mypy --strict clean.
- No functional changes to production decision logic. Stability preserved.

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
