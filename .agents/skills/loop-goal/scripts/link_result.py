#!/usr/bin/env python3
"""Register a main goal-level result under results/index.json and link it to a loop."""
from __future__ import annotations

import argparse
from pathlib import Path

from _common import append_text, find_loop_dir, read_json, relative_to_root, sha256_file, slugify, utc_now, write_json


def main() -> int:
    ap = argparse.ArgumentParser(description="Link a main result artifact to the current loop without copying large files into traces.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--loop", default="latest")
    ap.add_argument("--name", required=True)
    ap.add_argument("--path", required=True, help="Path to the main result artifact or directory, usually under results/.")
    ap.add_argument("--status", default="candidate", choices=["candidate", "accepted", "superseded", "rejected"])
    ap.add_argument("--notes", default="")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    loop_dir = find_loop_dir(root, args.loop)
    result_path = Path(args.path).expanduser().resolve()
    checksum = None
    if result_path.is_file() and result_path.stat().st_size <= 100 * 1024 * 1024:
        checksum = sha256_file(result_path)
    elif result_path.exists():
        checksum = "directory_or_large_file: record project-specific manifest"
    else:
        raise SystemExit(f"result path does not exist: {result_path}")
    index_path = root / "results" / "index.json"
    index = read_json(index_path, {"schema_version": "autoresearch-loop-v1", "results": []})
    index.setdefault("results", [])
    rec = {
        "name": args.name,
        "slug": slugify(args.name),
        "loop": loop_dir.name,
        "path": relative_to_root(root, result_path),
        "hash": checksum,
        "status": args.status,
        "registered_at_utc": utc_now(),
        "notes": args.notes,
    }
    index["updated_at_utc"] = utc_now()
    index["results"].append(rec)
    write_json(index_path, index)
    append_text(root / "records" / "RESULTS_LEDGER.md", f"| {args.name} | {loop_dir.name} | `{rec['path']}` | {checksum} | {args.status} | {args.notes} |\n")
    manifest = read_json(loop_dir / "manifest.json", {})
    manifest.setdefault("result_outputs", []).append(rec)
    write_json(loop_dir / "manifest.json", manifest)
    print(f"Linked result in {index_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
