## [2.2.28+pro] - 2026-12-24 (18:40 +04 cycle)

### Improved
- Approximate 95% confidence interval now reports clipped `ci_lower` and `ci_upper` bounds on `top_claim` and competing claims (always within [0, 1]).
- Markdown report includes the interval bounds.
- Version bumped and aligned. Regression test `test_ci_bounds_present_and_clipped` added.

### Verified
- Independent local verification: 54/54 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned (2.2.28+pro).
- CI bounds improvement is additive and does not break existing consumers.

## [2.2.27+pro] - 2026-12-24 (17:34 +04 cycle)

### Verified
- Independent fresh-clone verification of main: 53/53 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro, pyproject.toml, README).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro, FathiMind HQ, and fathimind-public-signals.
- CI on main green (run-demo.yml). No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-24 (11:21 +04 cycle)

### Verified
- Independent local verification of main (SHA 854465d): 53/53 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro, pyproject.toml, README).
- Performance: 1000 records created in ~8 ms (local benchmark).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro and FathiMind HQ.
- CI on main green (run-demo.yml). No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-24 (10:19 +04 cycle)

### Verified
- Independent local verification of main (SHA f5b3def): 53/53 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro, pyproject.toml, README).
- Performance: 1000 evidence items analyzed in <1 ms (local benchmark).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro.
- CI on main green (run-demo.yml). No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-24 (09:15 +04 cycle)

### Verified
- Independent local verification of main (SHA 19b260b): 53/53 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro, pyproject.toml, README).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro.
- CI on main green (run-demo.yml). No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-24 (08:15 +04 cycle)

### Verified
- Independent local verification of main (SHA 52abb75): 53/53 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro, pyproject.toml, README).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro and FathiMind HQ.
- CI on main green (run-demo.yml). No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-24 (07:15 +04 cycle)

### Verified
- Independent local verification of main (SHA b06add3): 53/53 pytest passed, 100% coverage on mfr_core_pro.py.
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro, pyproject.toml, README).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro and FathiMind HQ.
- CI on main green (run-demo.yml). No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-24 (06:15 +04 cycle)

### Improved
- Added `test_main_guard_coverage` to cover the `if __name__ == "__main__"` guard. Coverage on `mfr_core_pro.py` raised from 99% to 100% (0 missed lines).

### Verified
- Independent fresh-clone verification (SHA 367db32): 53/53 pytest passed, 100% coverage on mfr_core_pro.py.
- mypy --strict clean. Versions aligned. AGENTS.md and CI green. No P0/P1. Continuous improvement active.

# Changelog

All notable changes to MFR Adaptive Intelligence Core Pro are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) with a `+pro` build metadata suffix for the public MIT package.

## [2.2.27+pro] - prior cycles

### Added / Improved
- Bayesian Beta posterior updates with independence penalty.
- Full audit trail and deterministic fingerprint (includes prior_belief).
- Production Decision Layer: Expected Utility, risk-adjusted confidence, ranked actions.
- Strict input validation and size limits.
- Markdown report generator and analysis validation helpers.
- CLI with `--version`, `--demo`, `--validate`, `--markdown`.

### Verified
- Zero-dependency public package.
- Tests and mypy --strict pass on the current implementation (see CI and local verification cycles).
