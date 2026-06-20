#!/usr/bin/env python3
"""
diagnostic_diff.py — Compare two diagnostic metadata JSON files.

Usage:
    python3 tools/diagnostic_diff.py old.json new.json
    python3 tools/diagnostic_diff.py old.json new.json --json

Compares module statuses, durations, commands, and artifact names
between two build diagnostic metadata files. Reports added/removed
modules, changed statuses, and duration deltas.

Exit codes:
    0  — diff completed successfully (even if changes are found)
    1  — missing or invalid input file
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def load_metadata(path: str) -> dict[str, Any]:
    """Load and validate a diagnostic metadata JSON file."""
    p = Path(path)
    if not p.exists():
        print(f"Error: file not found — {path}", file=sys.stderr)
        sys.exit(1)
    if not p.is_file():
        print(f"Error: not a file — {path}", file=sys.stderr)
        sys.exit(1)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"Error: invalid JSON in {path} — {e}", file=sys.stderr)
        sys.exit(1)
    return data


def build_module_map(data: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Convert the modules list into a name-keyed dictionary."""
    modules = data.get("modules", [])
    return {m["name"]: m for m in modules}


def format_seconds(secs: float) -> str:
    """Format elapsed seconds in a human-friendly way."""
    if secs < 1:
        return f"{secs * 1000:.0f}ms"
    if secs < 60:
        return f"{secs:.1f}s"
    return f"{secs / 60:.1f}m"


def format_duration_delta(old_secs: float, new_secs: float) -> str:
    """Format a duration delta with sign."""
    delta = new_secs - old_secs
    sign = "+" if delta >= 0 else ""
    return f"{sign}{format_seconds(delta)}"


def colorize(text: str, color: str) -> str:
    """Apply ANSI color if stdout is a terminal."""
    if not sys.stdout.isatty():
        return text
    codes = {
        "green": "\033[92m",
        "red": "\033[91m",
        "yellow": "\033[93m",
        "cyan": "\033[96m",
        "bold": "\033[1m",
        "gray": "\033[90m",
        "reset": "\033[0m",
    }
    return f"{codes.get(color, '')}{text}{codes['reset']}"


def output_text(diff: dict[str, Any], old_path: str, new_path: str) -> None:
    """Print a human-readable diff to stdout."""
    has_changes = any(
        diff.get(k) for k in ("added", "removed", "changed_statuses", "changed_artifacts", "duration_deltas")
    )

    print(f"=== Diagnostic Diff: {old_path}  →  {new_path} ===")
    print(f"Old: {diff.get('old_commit', '?')}  ({diff.get('old_timestamp', '?')})")
    print(f"New: {diff.get('new_commit', '?')}  ({diff.get('new_timestamp', '?')})")
    print()

    if not has_changes:
        print(colorize("No differences found — modules are identical.", "green"))
        return

    # ── Summary header ──
    old_total = diff.get("old_total_modules", 0)
    new_total = diff.get("new_total_modules", 0)
    old_passed = diff.get("old_passed", 0)
    new_passed = diff.get("new_passed", 0)
    old_failed = diff.get("old_failed", 0)
    new_failed = diff.get("new_failed", 0)

    print(f"Summary: {old_total} modules → {new_total} modules")
    print(f"  Passed: {old_passed} → {new_passed}")
    print(f"  Failed: {old_failed} → {new_failed}")
    print()

    # ── Added modules ──
    if diff["added"]:
        print(colorize("── Added Modules ──", "green"))
        for m in diff["added"]:
            print(f"  + {colorize(m['name'], 'bold')}  ({m['status']}, {m['elapsed']})")
            if m.get("artifact"):
                print(f"    artifact: {m['artifact']}")
        print()

    # ── Removed modules ──
    if diff["removed"]:
        print(colorize("── Removed Modules ──", "red"))
        for m in diff["removed"]:
            print(f"  - {colorize(m['name'], 'bold')}  ({m['status']}, {m['elapsed']})")
            if m.get("artifact"):
                print(f"    artifact: {m['artifact']}")
        print()

    # ── Changed statuses ──
    if diff["changed_statuses"]:
        print(colorize("── Changed Statuses ──", "yellow"))
        for c in diff["changed_statuses"]:
            old_st = c["old_status"]
            new_st = c["new_status"]
            old_col = "green" if old_st == "PASS" else "red"
            new_col = "green" if new_st == "PASS" else "red"
            print(f"  ~ {colorize(c['name'], 'bold')}: {colorize(old_st, old_col)} → {colorize(new_st, new_col)}")
        print()

    # ── Duration deltas ──
    if diff["duration_deltas"]:
        print(colorize("── Duration Deltas ──", "cyan"))
        for d in diff["duration_deltas"]:
            tag = colorize("▲", "red") if d["delta_seconds"] > 1 else colorize("▼", "green") if d["delta_seconds"] < -1 else colorize("·", "gray")
            print(f"  {tag} {colorize(d['name'], 'bold')}: {d['old']} → {d['new']}  ({d['delta']})")
        print()

    # ── Changed artifact names ──
    if diff["changed_artifacts"]:
        print(colorize("── Changed Artifact Names ──", "yellow"))
        for c in diff["changed_artifacts"]:
            print(f"  ~ {colorize(c['name'], 'bold')}: {c['old_artifact'] or '(none)'} → {c['new_artifact'] or '(none)'}")
        print()


def output_json(diff: dict[str, Any]) -> None:
    """Print the diff as machine-readable JSON."""
    json.dump(diff, sys.stdout, indent=2, default=str)
    print()


def compute_diff(old_data: dict[str, Any], new_data: dict[str, Any]) -> dict[str, Any]:
    """Compare two metadata payloads and return a structured diff dict."""
    old_modules = build_module_map(old_data)
    new_modules = build_module_map(new_data)

    old_names = set(old_modules.keys())
    new_names = set(new_modules.keys())

    added_names = new_names - old_names
    removed_names = old_names - new_names
    common_names = old_names & new_names

    changed_statuses = []
    duration_deltas = []
    changed_artifacts = []

    for name in sorted(common_names):
        old_m = old_modules[name]
        new_m = new_modules[name]

        # Status change
        if old_m.get("status") != new_m.get("status"):
            changed_statuses.append({
                "name": name,
                "old_status": old_m.get("status", "UNKNOWN"),
                "new_status": new_m.get("status", "UNKNOWN"),
            })

        # Duration delta
        old_elapsed = old_m.get("elapsed_seconds", 0) or 0
        new_elapsed = new_m.get("elapsed_seconds", 0) or 0
        delta = new_elapsed - old_elapsed
        if abs(delta) > 0.01:
            duration_deltas.append({
                "name": name,
                "old_seconds": old_elapsed,
                "new_seconds": new_elapsed,
                "delta_seconds": round(delta, 3),
                "old": format_seconds(old_elapsed),
                "new": format_seconds(new_elapsed),
                "delta": format_duration_delta(old_elapsed, new_elapsed),
            })

        # Artifact change
        old_artifact = old_m.get("artifact")
        new_artifact = new_m.get("artifact")
        if old_artifact != new_artifact:
            changed_artifacts.append({
                "name": name,
                "old_artifact": old_artifact,
                "new_artifact": new_artifact,
            })

    added = [
        {
            "name": name,
            "status": new_modules[name].get("status", "UNKNOWN"),
            "elapsed": format_seconds(new_modules[name].get("elapsed_seconds", 0) or 0),
            "artifact": new_modules[name].get("artifact"),
        }
        for name in sorted(added_names)
    ]

    removed = [
        {
            "name": name,
            "status": old_modules[name].get("status", "UNKNOWN"),
            "elapsed": format_seconds(old_modules[name].get("elapsed_seconds", 0) or 0),
            "artifact": old_modules[name].get("artifact"),
        }
        for name in sorted(removed_names)
    ]

    return {
        "old_commit": old_data.get("commit", "?"),
        "new_commit": new_data.get("commit", "?"),
        "old_timestamp": old_data.get("generated_at", "?"),
        "new_timestamp": new_data.get("generated_at", "?"),
        "old_total_modules": old_data.get("total_modules", 0),
        "new_total_modules": new_data.get("total_modules", 0),
        "old_passed": old_data.get("passed", 0),
        "new_passed": new_data.get("passed", 0),
        "old_failed": old_data.get("failed", 0),
        "new_failed": new_data.get("failed", 0),
        "added": added,
        "removed": removed,
        "changed_statuses": changed_statuses,
        "duration_deltas": duration_deltas,
        "changed_artifacts": changed_artifacts,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compare two diagnostic metadata JSON files.",
        epilog=(
            "Exit codes: 0 = diff completed, 1 = missing/invalid input.\n"
            "Examples:\n"
            "  %(prog)s diagnostic/build-old.json diagnostic/build-new.json\n"
            "  %(prog)s old.json new.json --json\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("old", help="Path to the older diagnostic metadata JSON file")
    parser.add_argument("new", help="Path to the newer diagnostic metadata JSON file")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output diff as machine-readable JSON instead of human-readable text",
    )
    return parser.parse_args(argv)


def main() -> None:
    args = parse_args()

    old_data = load_metadata(args.old)
    new_data = load_metadata(args.new)

    diff = compute_diff(old_data, new_data)

    if args.json:
        output_json(diff)
    else:
        output_text(diff, args.old, args.new)


if __name__ == "__main__":
    main()
