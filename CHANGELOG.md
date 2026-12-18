## 2.2.26+pro — 2026-12-18 (cycle)

### Fixed
- Strict mypy type error on ranked_actions sort key (Dict values inferred as object). Annotated ranked_actions as List[Dict[str, Any]]. CI type-check job now passes.
- Version aligned to 2.2.26+pro.

### Verified
- Local: 44/44 pytest passed, 93% coverage, mypy --strict clean.
- No P0/P1. Existing behavior unchanged. Public contract preserved.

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
