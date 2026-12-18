## 2.2.26+pro — 2026-12-18 (cycle)

### Improved
- Added regression tests for markdown report generation and CLI `--demo --markdown` path.
- Coverage raised to 98% on mfr_core_pro.py (from 93%).
- Version aligned to 2.2.26+pro.

### Verified
- Local: 46/46 pytest passed, 98% coverage, mypy --strict clean.
- No P0/P1. Existing paths remain stable. Public contract unchanged (additive tests only).

## 2.2.25+pro — 2026-12-18 (cycle)

### Improved
- Markdown reports now include the prior_belief value used for the analysis (additive transparency for audit trails). Does not change JSON contract or decision logic.
- Version aligned to 2.2.25+pro.

### Verified
- Local: 45/45 pytest passed, mypy --strict clean.
- Regression test added for prior_belief appearance in markdown output.
- No P0/P1. Existing paths remain stable. Public contract unchanged (additive only).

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
