#!/usr/bin/env python3
"""Create a resource-resolution entry when data, APIs, papers, tools, or compute are missing."""
from __future__ import annotations

import argparse
from pathlib import Path

from _common import append_text, find_loop_dir, read_json, utc_now, write_json


def main() -> int:
    ap = argparse.ArgumentParser(description="Record a blocker-resolution plan instead of stopping at a missing dependency.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--loop", default="latest")
    ap.add_argument("--need", required=True, help="Missing resource or blocker.")
    ap.add_argument("--category", required=True, choices=["dataset", "paper", "api", "software", "compute", "instrument", "credential", "algorithm", "other"])
    ap.add_argument("--attempted", action="append", default=[], help="Route tried. Repeat as needed.")
    ap.add_argument("--fallback", action="append", default=[], help="Open-source/local workaround. Repeat as needed.")
    ap.add_argument("--status", default="pending", choices=["pending", "resolved", "blocked", "not_applicable"])
    ap.add_argument("--evidence", default="")
    ap.add_argument("--decision", default="")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    loop_dir = find_loop_dir(root, args.loop)
    rec = {
        "need": args.need,
        "category": args.category,
        "attempted_routes": args.attempted,
        "fallback_routes": args.fallback,
        "status": args.status,
        "evidence": args.evidence,
        "decision": args.decision,
        "recorded_at_utc": utc_now(),
    }
    manifest = read_json(loop_dir / "manifest.json", {})
    manifest.setdefault("resource_resolution", []).append(rec)
    manifest["resource_resolution_status"] = args.status
    write_json(loop_dir / "manifest.json", manifest)
    attempted = "; ".join(args.attempted) or "TBD"
    fallback = "; ".join(args.fallback) or "TBD"
    row = f"| {args.need} | {args.status} | {attempted} | {fallback} | {args.evidence} | {args.decision} |\n"
    append_text(loop_dir / "resource_log.md", "\n## Resource entry - " + utc_now() + "\n\n" + row)
    append_text(root / "records" / "RESOURCE_LEDGER.md", f"| {loop_dir.name} | {args.need} | {args.status} | {args.decision or fallback} | {args.evidence} |\n")
    print(f"Recorded resource resolution in {loop_dir / 'resource_log.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
