# Changelog

## [2.2.1+pro] - 2026-11-29

### Changed
- Updated `schemas/analysis.schema.json` to require and fully describe the Production Decision Layer fields (`expected_utility`, `risk_adjusted_confidence`, `ranked_actions`).
- Added regression test `test_decision_layer_fields_present_and_valid` covering empty and strong-evidence paths plus contract validation.

### Verified
- 39 tests passed. 99%+ coverage. mypy --strict clean. Schema JSON valid. No functional change to analysis logic.

## [2.2.0+pro] - 2026-11-29

### Added — Production Decision Layer
- **expected_utility**: Risk-adjusted expected utility score derived from confidence and CI width.
- **risk_adjusted_confidence**: Confidence penalized by uncertainty (CI width).
- **ranked_actions**: Priority-ordered actionable recommendations with urgency levels (COLLECT_MORE_EVIDENCE, RESOLVE_CONFLICT, INCREASE_SAMPLE, VERIFY_INDEPENDENCE, PROCEED_WITH_DECISION, MONITOR_AND_RETEST).
- Strict stability enum enforcement in `validate_analysis_report` (`stable` | `provisional` | `unstable` only).
- Production contract now requires the three new Decision Layer fields.

### Why this matters
This turns the core from a pure analysis engine into a production decision system ready for automated pipelines, agent orchestration, and high-stakes use.

### Verified
- Backward compatible for valid analysis paths.
- All previous regression coverage retained.
- Version bumped across version.py + pyproject.toml.

## [2.1.84+pro] - 2026-11-29

### Added
- Finite-number checks for confidence and decision_confidence in validate_analysis_report (contract reliability).
- Regression test covering non-finite values in report validation.
- Demo path coverage via main() call in tests.

### Verified
- 38 tests passed. 99%+ coverage. mypy --strict clean. No functional change to valid analysis paths.
