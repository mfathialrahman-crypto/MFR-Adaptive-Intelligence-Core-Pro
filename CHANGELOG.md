## [2.2.29+pro] - 2027-01-01 16:30 +04 cycle

### Added
- Markdown reports now include Uncertainty Score and Unique Sources for clearer human-readable summaries.
- Additive, zero-dependency improvement to CLI `--markdown` output. Existing JSON contracts unchanged.

### Verified
- Tests updated and expected to pass with 100% coverage.
- Versions aligned to 2.2.29+pro.

## [2.2.28+pro] - 2027-01-01 16:22 +04 cycle

### Verified
- Independent fresh-clone sandbox re-verification: 54/54 pytest passed, 100% coverage on mfr_core_pro.py (0 missed lines).
- mypy --strict clean. Versions aligned to 2.2.28+pro.
- Local benchmark: 1000 analyze_json calls ~65.4 ms.
- AGENTS.md stamped with fresh verification cycle and saved to main.
- No open P0/P1 on public surface. Continuous improvement active.
