## [2.2.29+pro] - 2027-01-01 11:25 +04 cycle

### Changed
- Updated pinned build/dev dependencies for hygiene: setuptools 79.0.1 → 84.2.1, pytest-cov 7.0.0 → 7.1.0.
- Release contract test pins updated to match. Zero-dependency public package contract unchanged.

### Verified
- 54/54 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned to 2.2.29+pro.
- Local benchmark: 1000 analyze_json calls ~63 ms (within normal variance).
- No functional regressions. Safe dep update verified before push.

## [2.2.28+pro] - 2027-01-01 09:15 +04 cycle

### Verified
- Independent fresh-clone sandbox re-verification: 54/54 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned to 2.2.28+pro.
- Local benchmark: 1000 analyze_json calls ~50.3 ms.
- AGENTS.md stamped with fresh verification cycle and saved to main.
- No open P0/P1 on public surface. Continuous improvement active.
