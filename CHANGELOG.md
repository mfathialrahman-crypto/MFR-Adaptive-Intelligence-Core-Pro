## [2.2.28+pro] - 2026-12-25 19:40 +04 cycle

### Added
- Batch analysis support: `analyze_json_or_batch` and CLI auto-detect JSON array of records (max 100). Returns list of reports. Markdown output separates reports with `---`.
- Tests for single, batch, empty, oversized, invalid item, and CLI markdown batch path.

### Verified
- 60/60 pytest passed, 99% coverage on mfr_core_pro.py.
- mypy --strict clean. Versions aligned (2.2.28+pro).
- Local benchmark: 1000 analyze_json still ~39 ms.
- No P0/P1 issues. Continuous improvement active.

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
