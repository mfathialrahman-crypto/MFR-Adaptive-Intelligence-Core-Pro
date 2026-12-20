## Unreleased — 2026-12-21 verification cycle

### Documented
- Independent verification cycle (2026-12-21T02:23+04): Fresh clone of Core Pro v2.2.27+pro. pytest 52/52 passed, 99% coverage on mfr_core_pro.py, mypy --strict clean (Python 3.10). AGENTS.md review stamp refreshed. No P0/P1 issues. Stability preserved. Continuous improvement active.
- Independent verification cycle (2026-12-21T01:17+04): Fresh clone of Core Pro v2.2.27+pro. pytest 52/52 passed, 99% coverage on mfr_core_pro.py, mypy --strict clean (Python 3.10). AGENTS.md review stamp refreshed. No P0/P1 issues. Stability preserved. Continuous improvement active.
- Independent verification cycle (2026-12-21T00:15+04): Fresh download of Core Pro v2.2.27+pro. pytest 52/52 passed, 99% coverage on mfr_core_pro.py, mypy --strict clean (Python 3.10). AGENTS.md review stamp refreshed. No P0/P1 issues. Stability preserved. Continuous improvement active.

## Unreleased — 2026-12-20 verification cycle

### Documented
- Independent verification cycle (2026-12-20T23:16+04): Fresh clone of Core Pro v2.2.27+pro. pytest 52/52 passed, 99% coverage on mfr_core_pro.py, mypy --strict clean. AGENTS.md review stamp refreshed. No P0/P1 issues. Stability preserved. Continuous improvement active.

## 2.2.27+pro — 2026-12-19 (verified P0 restore)

### Fixed
- Restored complete functional `mfr_core_pro.py` after it was reduced to a non-functional placeholder on main.
- Aligned implementation to current contract: actual prior_belief in Beta prior, single conjugate update (no reliability double-count), prior_belief included in fingerprint and report, effective_independent_weight in evidence_summary, prior_belief in Markdown output.

### Verified
- Local: 48/48 pytest passed, 98% coverage on mfr_core_pro.py, mypy --strict clean.
- CLI paths (`--version`, `--demo`, `--markdown`, file input) succeed.
- Public contract preserved.

## 2.2.27+pro — 2026-12-19 (P0 restore)

### Fixed
- Restored complete `mfr_core_pro.py` after accidental truncation to placeholder text (0 functional lines). Core module was non-functional on main.
- Restored from commit 55d5527 (v2.2.27+pro fingerprint includes prior_belief) with docstring version aligned to 2.2.27+pro.

### Verified
- Local: 48/48 pytest passed, 98% coverage on mfr_core_pro.py, mypy --strict clean.
- CLI: `--version`, `--demo`, sample_record.json path all succeed.
- Public contract and version string unchanged.

## 2.2.27+pro — 2026-12-19 (cycle, continued)

### Fixed
- mypy --strict: ranked_actions typed as List[Dict[str, Any]], utility cast to float, action access via str()/get(). Unblocks CI type-check job. No logic change.

### Verified
- Local: 48/48 pytest passed, mypy --strict clean.
- Public contract unchanged.

## 2.2.27+pro — 2026-12-19 (cycle)

### Improved
- Fingerprint now includes `prior_belief` (rounded to 6 decimals). Two analyses that differ only in prior produce distinct fingerprints, strengthening replayable audit trails. Additive; does not change decision logic or required report fields.
- Version aligned to 2.2.27+pro.

### Verified
- Local: 48/48 pytest passed after adding regression test, mypy --strict clean.
- Existing paths remain stable. Public contract unchanged (fingerprint is opaque).

## 2.2.26+pro — 2026-12-18 (cycle)

### Improved
- Markdown reports now include the prior_belief value used for the analysis (additive transparency for audit trails). Does not change JSON contract or decision logic.
- Version aligned to 2.2.26+pro.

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

## 2.2.27+pro — 2026-12-20 (cycle, edge coverage)

### Improved
- Added regression tests for markdown edge paths (missing top_claim), invalid stability validation, empty stdin CLI, markdown-on-file CLI, and FileNotFoundError path.
- Coverage on mfr_core_pro.py raised from 98% to 99% (only the standard `if __name__` guard remains uncovered).
- No logic, contract, or public API changes.

### Verified
- Local: 52/52 pytest passed, 99% coverage, mypy --strict clean.
- Existing decision paths and fingerprints unchanged.
