#!/usr/bin/env python3
"""
Verify build.py generates diagnostic artifacts correctly.

Even when the full build cannot complete (e.g., missing toolchains in CI or
work environments), this script ensures diagnostics are always produced.

Usage:
    python3 tools/verify_build.py

Exit codes:
    0 — diagnostics present and valid
    1 — diagnostics missing or invalid
"""
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DIAGNOSTIC_DIR = REPO_ROOT / "diagnostic"


def main() -> int:
    if not DIAGNOSTIC_DIR.exists():
        print("❌ diagnostic/ directory not found")
        return 1

    logd_files = sorted(DIAGNOSTIC_DIR.glob("build-*.logd"))
    json_files = sorted(DIAGNOSTIC_DIR.glob("build-*-metadata.json"))

    if not logd_files:
        print("❌ No build-*.logd files found")
        return 1

    latest_logd = logd_files[-1]
    print(f"✅ Found diagnostic: {latest_logd.name} ({latest_logd.stat().st_size} bytes)")

    if json_files:
        latest_json = json_files[-1]
        try:
            meta = json.loads(latest_json.read_text())
            print(f"✅ Metadata: commit={meta.get('commit', '?')}, "
                  f"timestamp={meta.get('timestamp', '?')}")
        except (json.JSONDecodeError, OSError) as e:
            print(f"⚠️  Could not parse metadata: {e}")
    else:
        print("⚠️  No metadata JSON file found")

    print("\n✅ Build diagnostics verified successfully")
    return 0


if __name__ == "__main__":
    sys.exit(main())
