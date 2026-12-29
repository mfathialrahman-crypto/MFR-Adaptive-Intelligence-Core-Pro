## [2.2.28+pro] - 2026-12-29 cycle

### Added
- Additive `evidence_summary.unique_sources` count for source diversity tracking.
- Additive `uncertainty_score` (variance-derived, [0,1]) on every analysis report for clearer decision risk signaling.
- Zero-dependency; existing required fields and contracts unchanged.

### Verified
- 54/54 existing tests still pass; new fields covered by updated regression test.
- mypy --strict clean. Versions aligned to 2.2.28+pro.

## [2.2.27+pro] - 2026-12-27 18:34 +04 cycle

### Verified
- Independent fresh-clone verification of main: 54/54 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro).
- Local benchmark: 1000 analyze_json calls in ~61.8 ms.
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro.
- No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-27 15:20 +04 cycle

### Verified
- Independent fresh-clone verification of main: 54/54 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro).
- Local benchmark: 1000 analyze_json calls in ~56.5 ms.
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro.
- No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-27 14:20 +04 cycle

### Verified
- Independent fresh-clone verification of main: 54/54 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro.
- No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-27 10:17 +04 cycle

### Verified
- Independent local verification of main: 54/54 pytest passed, mypy --strict clean.
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro.
- No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-26 release contract

### Changed
- Dev tools are exact pins: pytest==9.2.0, pytest-cov==7.0.0, mypy==2.5.0, setuptools==79.0.1.
- CI coverage gate is `--cov-fail-under=100` on `mfr_core_pro.py`. The README no longer restates a coverage percent.
- The type-check job installs `.[dev]` instead of an unpinned `mypy`.
- Version alignment also requires the version string in README.md.
- `test_release_contract_pins_and_coverage_gate` locks the pins and the gate.

## [2.2.27+pro] - 2026-12-26 07:13 +04 cycle

### Verified
- Independent fresh-clone verification of main: 53/53 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro).
- Local benchmark: 1000 analyze_json calls in ~60.7 ms.
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro.
- No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-26 04:20 +04 cycle

### Verified
- Independent inspection of main: CI green on latest push. Versions aligned (2.2.27+pro).
- Prior verified cycle: 53/53 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines), mypy --strict clean.
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro and FathiMind HQ.
- No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-26 03:19 +04 cycle

### Verified
- Independent fresh-clone verification of main: 53/53 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro).
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro.
- No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-25 18:36 +04 cycle

### Verified
- Independent fresh-clone verification of main: 53/53 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro).
- Local benchmark: 1000 analyze_json calls in ~50.3 ms.
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro.
- No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-25 17:32 +04 cycle

### Verified
- Independent fresh-clone verification of main: 53/53 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro).
- Local benchmark: 1000 analyze_json calls in ~50.1 ms.
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro.
- No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-25 15:20 +04 cycle

### Verified
- Independent fresh-clone verification of main: 53/53 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro).
- Local benchmark: 1000 analyze_json calls in ~44.1 ms.
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro.
- No open P0/P1 on public surface. Continuous improvement active.

## [2.2.27+pro] - 2026-12-25 14:14 +04 cycle

### Verified
- Independent fresh-clone verification of main: 53/53 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned (version.py = 2.2.27+pro).
- Local benchmark: 1000 analyses in ~32.2 ms.
- AGENTS.md stamped with fresh verification cycle and saved to main on Core Pro.
- Public signals (fathimind-public-signals) STATUS.md, README.md, and CI version check refreshed to match.
- No open P0/P1 on public surface. Continuous improvement active.
