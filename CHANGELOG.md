## [2.2.28+pro] - 2026-12-22

### Improved
- Hardened Beta posterior variance calculation against near-zero totals and extreme low-weight evidence (prevents potential NaN/Inf CI widths).
- Added regression test for numerical robustness on low-weight evidence.

### Verified
- Independent local verification after change: full pytest suite passes with high coverage; mypy --strict clean.
- Versions aligned across version.py, pyproject.toml, and README.md.

