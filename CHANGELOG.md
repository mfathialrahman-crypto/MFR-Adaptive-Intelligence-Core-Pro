## [2.2.27+pro] - 2026-12-24 (06:15 +04 cycle)

### Improved
- Added `test_main_guard_coverage` to cover the `if __name__ == "__main__"` guard. Coverage on `mfr_core_pro.py` raised from 99% to 100% (0 missed lines).

### Verified
- Independent fresh-clone verification (SHA 367db32): 53/53 pytest passed, 100% coverage on mfr_core_pro.py.
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro, pyproject.toml, README).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro and FathiMind HQ.
- CI on main green (run-demo.yml). No open P0/P1 on public surface. Continuous improvement active.

# Changelog

All notable changes to MFR Adaptive Intelligence Core Pro are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) with a `+pro` build metadata suffix for the public MIT package.

## [2.2.27+pro] - 2026-12-24 (05:20 +04 cycle)

### Verified
- Independent fresh-clone verification (SHA fefdcae): 52/52 pytest passed, 99% coverage on mfr_core_pro.py (1 missed: __main__ guard at line 477).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro, pyproject.toml, README).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro and FathiMind HQ.
- CI on main green (run-demo.yml). No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-24 (04:25 +04 cycle)

### Verified
- Independent fresh-clone verification (SHA c799f48): 52/52 pytest passed, 99% coverage on mfr_core_pro.py (1 missed: __main__ guard at line 477).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro, pyproject.toml, README).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro and FathiMind HQ.
- CI on main green (run-demo.yml). No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-24 (02:18 +04 cycle)

### Verified
- Independent fresh-clone verification (SHA d4f317b): 52/52 pytest passed, 99% coverage on mfr_core_pro.py (1 missed: __main__ guard at line 477).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro, pyproject.toml, README).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro and FathiMind HQ.
- CI on main green (run-demo.yml). No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-23 (17:30 +04 cycle)

### Verified
- Independent fresh-clone verification (SHA d656b2e): 52/52 pytest passed, 99% coverage on mfr_core_pro.py (1 missed: __main__ guard at line 477).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro, pyproject.toml, README).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro and FathiMind HQ.
- CI on main green (run-demo.yml). No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-23 (08:14 +04 cycle)

### Verified
- Independent fresh-clone verification (SHA d7ca185): 52/52 pytest passed, 99% coverage on mfr_core_pro.py (1 missed: __main__ guard at line 477).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro, pyproject.toml, README).
- AGENTS.md stamped with fresh verification cycle and saved to main.
- CI on main green (run-demo.yml). No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-23 (07:15 +04 cycle)

### Verified
- Independent fresh-clone verification (SHA 3bf4d37): 52/52 pytest passed, 99% coverage on mfr_core_pro.py (1 missed: __main__ guard at line 477).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro, pyproject.toml, README).
- AGENTS.md stamped with fresh verification cycle and saved to main.
- CI on main green (run-demo.yml). No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-23 (05:19 +04 cycle)

### Verified
- Independent fresh-clone verification: 52/52 pytest passed, 99% coverage on mfr_core_pro.py (1 missed: __main__ guard at line 477).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro, pyproject.toml, README).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro and FathiMind HQ.
- No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-23 (00:17 +04 cycle)

### Verified
- Independent fresh-clone verification: 52/52 pytest passed, 99% coverage on mfr_core_pro.py (1 missed: __main__ guard).
- mypy --strict clean. Versions aligned (version.py + pyproject.toml + README).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro and FathiMind HQ.
- No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-22 (17:35 +04 cycle)

### Verified
- Independent local clone verification: 52/52 pytest passed, 99% coverage on mfr_core_pro.py (1 missed: __main__ guard).
- mypy --strict clean. Versions aligned (version.py + pyproject.toml + README).
- AGENTS.md stamped with fresh verification cycle and saved to main.
- CI on main green. No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-21

### Fixed
- Restored full `AGENTS.md` engineering constitution after accidental placeholder regression.
- Restored functional `CHANGELOG.md`.

### Verified
- Fresh independent verification cycle (2026-12-21 05:25 +04): 52/52 pytest, 99% coverage, mypy --strict clean.
- Independent local clone verification (2026-12-21 09:18 +04): 52/52 pytest passed, 99% coverage confirmed, versions aligned, AGENTS.md updated with cycle stamp.

### Notes
- Versions remain aligned across `version.py`, `pyproject.toml`, and `README.md`.
- Core implementation (`mfr_core_pro.py`) is stable; previous placeholder incidents on the core were corrected in earlier commits.
- Cloudflare private Worker adapter (PR #19) is CI-green and locally verified; deployment remains gated pending Access/MFA and runtime measurements.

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

## [2.2.27+pro] - 2026-12-21 (10:19 +04 cycle)

### Verified
- Independent local clone: 52/52 pytest passed, 99% coverage on mfr_core_pro.py.
- AGENTS.md stamped with fresh verification cycle.
- Versions remain aligned across version.py, pyproject.toml, and README.md.

## [2.2.27+pro] - 2026-12-21 (12:26 +04 cycle)

### Verified
- Independent local clone verification: 52/52 pytest passed, 99% coverage on mfr_core_pro.py (1 missed: __main__ guard).
- AGENTS.md stamped with fresh verification cycle and pushed.
- Versions remain aligned. CI green. No open P0/P1.

## [2.2.27+pro] - 2026-12-21 (13:19 +04 cycle)

### Verified
- Independent local clone verification: 52/52 pytest passed, 99% coverage on mfr_core_pro.py (1 missed: __main__ guard).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro and FathiMind HQ.
- Versions remain aligned. CI green. No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-21 (14:15 +04 cycle)

### Verified
- Independent local clone verification: 52/52 pytest passed, 99% coverage on mfr_core_pro.py (1 missed: __main__ guard).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro and FathiMind HQ.
- Versions remain aligned. CI green. No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-22 (04:22 +04 cycle)

### Verified
- Independent remote and local verification: 52/52 pytest passed, 99% coverage on mfr_core_pro.py (1 missed: __main__ guard).
- mypy --strict clean. Versions aligned (version.py + pyproject.toml + README).
- AGENTS.md stamped with fresh verification cycle and saved to main.
- CI on main green. No open P0/P1 on public surface. Continuous improvement active.
