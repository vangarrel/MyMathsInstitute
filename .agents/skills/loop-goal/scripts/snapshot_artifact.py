#!/usr/bin/env python3
"""Copy a small significant artifact into a loop trace as a snapshot.

Use this for plots, expected-vs-output examples, compact CSV summaries, or images that
make the loop understandable. Do not use it for full datasets or large run directories.
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from _common import ensure_dir, find_loop_dir, read_json, relative_to_root, sha256_file, slugify, utc_now, write_json


def main() -> int:
    ap = argparse.ArgumentParser(description="Copy a small artifact into results_snapshots/, figures/, or artifacts/ inside a loop trace.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--loop", default="latest")
    ap.add_argument("--source", required=True)
    ap.add_argument("--kind", default="results_snapshots", choices=["results_snapshots", "figures", "artifacts", "logs", "checks"])
    ap.add_argument("--label", default="")
    ap.add_argument("--max-mb", type=float, default=10.0)
    ap.add_argument("--notes", default="")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    loop_dir = find_loop_dir(root, args.loop)
    src = Path(args.source).expanduser().resolve()
    if not src.is_file():
        raise SystemExit(f"source must be a file: {src}")
    max_bytes = int(args.max_mb * 1024 * 1024)
    if src.stat().st_size > max_bytes:
        raise SystemExit(f"source is {src.stat().st_size} bytes, above snapshot cap {max_bytes}. Link it as a main result or data manifest instead.")
    label = slugify(args.label or src.stem, 50)
    dest = loop_dir / args.kind / f"{label}{src.suffix}"
    ensure_dir(dest.parent)
    shutil.copy2(src, dest)
    rec = {
        "source": relative_to_root(root, src),
        "snapshot": relative_to_root(root, dest),
        "hash": sha256_file(dest),
        "kind": args.kind,
        "created_at_utc": utc_now(),
        "notes": args.notes,
    }
    manifest = read_json(loop_dir / "manifest.json", {})
    manifest.setdefault("snapshot_outputs", []).append(rec)
    write_json(loop_dir / "manifest.json", manifest)
    metrics = read_json(loop_dir / "metrics.json", {})
    metrics.setdefault("snapshot_outputs", []).append(rec)
    write_json(loop_dir / "metrics.json", metrics)
    print(dest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
