## 2.2.25+pro — 2026-12-18 (cycle)

### Improved
- Expanded test suite with coverage for `report_to_markdown`, `validate_analysis_report` edge cases, and CLI paths (`--version`, `--demo --markdown --validate`, file input, missing file, empty/invalid stdin).
- Coverage raised from 93% to 99% on `mfr_core_pro.py` (52 tests). Remaining uncovered lines are the standard `if __name__ == "__main__"` guard.
- Version aligned to 2.2.25+pro across version.py, module docstring, pyproject.toml, and README.

### Verified
- Local: 52/52 pytest passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
- No P0/P1. Existing analysis, decision layer, and public contract unchanged. Additive test-only improvement.
- Stability preserved.

## 2.2.24+pro — 2026-12-18 (cycle)

### Fixed
- Bayesian Beta update no longer double-counts evidence reliability. Previously `effective_weight` already multiplied by reliability, then alpha/beta added `effective_weight * reliability` again. Now uses a single conjugate update: evidence weight (with independence penalty) contributes success/failure mass proportional to reliability. Weak evidence is influenced correctly; strong evidence still dominates.
- Version aligned to 2.2.24+pro.

### Verified
- Local: 47/47 pytest passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
- Regression test added for exact posterior mean under single-evidence case (0.6 expected).
- No P0/P1. Existing high-evidence paths remain stable. Public contract unchanged (additive only).

## 2.2.23+pro — 2026-12-17 (cycle)

### Improved
- Analysis reports now include `prior_belief` (the input prior used for the Beta update). Additive field for stronger replayable audit trails. Does not change existing required fields or JSON contract for consumers that ignore unknown fields.
- Version aligned to 2.2.23+pro.

### Verified
- Local: 46/46 pytest passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
- No P0/P1. Stability preserved. Public contract strengthened additively.

## 2.2.22+pro — 2026-12-17 (cycle)

### Fixed
- Bayesian update now correctly seeds the Beta prior from `prior_belief` (previously always used 0.5 regardless of the supplied prior). Weak evidence is now properly influenced by the stated prior; strong evidence still dominates.
- Version aligned to 2.2.22+pro.

### Verified
- Local: 46/46 pytest passed, 99% coverage on mfr_core_pro.py, mypy --strict clean.
- Regression test added for prior influence and shrinkage under strong evidence.
- No P0/P1. Existing high-evidence paths remain stable.
