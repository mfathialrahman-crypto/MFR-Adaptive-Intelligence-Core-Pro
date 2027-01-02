## [2.2.29+pro] - 2027-01-02 19:25 +04 cycle

### Fixed (P0)
- Restored full functional mfr_core_pro.py, test_mfr_core_pro.py, README.md, and CHANGELOG.md after accidental empty-file push that wiped core implementation and tests.
- Source restored from verified commit f1a2cde (full Bayesian decision layer + 58-test suite).
- Version strings aligned to 2.2.29+pro.
- Local verification: 58/58 pytest passed in 0.10s. No functional regressions. Public contracts preserved.

### Verified
- python3 -m py_compile mfr_core_pro.py succeeded.
- All existing tests pass; core decision layer (Evidence → Bayesian → Verification → ranked actions) operational.

## [2.2.29+pro] - 2027-01-02 02:20 +04 cycle

## [Unreleased]
### Verified
- Independent verification cycle (2027-01-02 13:16 +04): 58/58 pytest, 100% coverage, mypy --strict clean. Constitution stamp refreshed to current cycle. No functional changes.
- Independent verification cycle (2027-01-02 10:18 +04): 58/58 pytest, 100% coverage, mypy --strict clean. Constitution stamp refreshed. No functional changes.

### Added
- Expanded test suite to 58 tests covering full CLI argument paths (file, stdin, tty, errors, validate failure via monkeypatch), from_json edge cases (non-string alternatives/evidence, invalid created_at), and high-independent-count suggestion branch.

### Changed
- Added `# pragma: no cover` to the `if __name__ == "__main__"` entrypoint (standard practice for 100% gate).

### Verified
- 58/58 pytest passed. Coverage 100% on mfr_core_pro.py (0 missed lines after pragma).
- mypy --strict clean.
- CI gate `--cov-fail-under=100` now satisfied.
- No functional regressions. Public decision contracts unchanged.
