## 2.2.20+pro — 2026-12-15 (cycle)

### Improved
- Decision layer: expected utility now incorporates a claim-separation factor so larger gaps between the top claim and the runner-up increase effective utility (more decisive when evidence is clear).
- Conflict resolution: when status is CONFLICTING_EVIDENCE, the report now includes an explicit `conflict_explanation` describing the top two claims and the numeric gap.
- Audit transparency: every analysis report now includes `source_diversity` (count of unique sources).
- Validation: `validate_analysis_report` now checks numeric ranges for confidence/utility/risk fields and validates the structure of each `ranked_actions` item.

### Notes
- New fields are additive (`conflict_explanation`, `source_diversity`). Existing required contract unchanged.
- Zero-dependency preserved. All prior tests continue to pass.


## 2.2.19+pro — 2026-12-14 (cycle)

### Fixed
- Schema contract: aligned `schemas/analysis.schema.json` `ranked_actions` items to the actual runtime shape (`action`, `utility`, `risk`) produced by the decision layer. Previous schema required `priority`/`reason`/`urgency` which the implementation never emitted, creating public contract drift.
- Version aligned across version.py, pyproject.toml, README, and module docstring.

### Verified
- Local verification: 43/43 pytest passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
