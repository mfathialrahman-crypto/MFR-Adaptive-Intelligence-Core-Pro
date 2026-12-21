#!/usr/bin/env python3
"""Prepare Cloudflare's source-bundled Worker directory from canonical modules.

The repository root remains the single source of truth. Generated copies in
cloudflare/ are ignored by Git and refreshed before local or CI execution.
"""

from __future__ import annotations

import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKER_DIR = ROOT / "cloudflare"
MODULES = ("mfr_core_pro.py", "version.py")


def main() -> int:
    if not WORKER_DIR.is_dir():
        raise SystemExit("Cloudflare Worker directory is missing.")

    for module_name in MODULES:
        source = ROOT / module_name
        destination = WORKER_DIR / module_name
        if not source.is_file():
            raise SystemExit(f"Canonical source module is missing: {module_name}")

        source_bytes = source.read_bytes()
        temporary = destination.with_name(destination.name + ".tmp")
        temporary.write_bytes(source_bytes)
        temporary.replace(destination)

        digest = hashlib.sha256(source_bytes).hexdigest()
        print(f"Prepared {module_name}; sha256={digest}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
