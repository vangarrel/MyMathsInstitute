#!/usr/bin/env python3
"""Register a real dataset or source-data manifest under root data/.

This script does not generate synthetic data. It records where real data came from,
which license/terms apply, and how a later loop can verify the exact bytes or version.
"""
from __future__ import annotations

import argparse
import shutil
import urllib.request
from pathlib import Path

from _common import ensure_dir, read_json, sha256_file, slugify, utc_now, write_json, append_text


def main() -> int:
    ap = argparse.ArgumentParser(description="Register or download a real dataset into the root data/ ledger.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--name", required=True)
    ap.add_argument("--source-url", default="", help="Dataset URL, DOI, repository URL, or landing page.")
    ap.add_argument("--local-path", default="", help="Existing local data path to register.")
    ap.add_argument("--download", action="store_true", help="Download --source-url into data/downloads/. Use only for URLs that are allowed to be downloaded.")
    ap.add_argument("--license", default="unknown")
    ap.add_argument("--version", default="unknown")
    ap.add_argument("--description", default="")
    ap.add_argument("--expected-use", default="")
    ap.add_argument("--notes", default="")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    ensure_dir(root / "data" / "manifests")
    slug = slugify(args.name, 50)
    local_path = Path(args.local_path).expanduser().resolve() if args.local_path else None
    downloaded = False
    if args.download:
        if not args.source_url:
            raise SystemExit("--download requires --source-url")
        ensure_dir(root / "data" / "downloads")
        filename = Path(args.source_url.split("?")[0]).name or f"{slug}.download"
        local_path = root / "data" / "downloads" / filename
        with urllib.request.urlopen(args.source_url, timeout=60) as r, local_path.open("wb") as f:
            shutil.copyfileobj(r, f)
        downloaded = True

    checksum = None
    size_bytes = None
    location = ""
    if local_path:
        location = str(local_path)
        if local_path.is_file():
            checksum = sha256_file(local_path)
            size_bytes = local_path.stat().st_size
        elif local_path.is_dir():
            files = sorted([p for p in local_path.rglob("*") if p.is_file()])
            size_bytes = sum(p.stat().st_size for p in files)
            checksum = f"directory:{len(files)} files; use project-specific manifest for full hashing"
        elif not downloaded:
            raise SystemExit(f"local path does not exist: {local_path}")

    manifest = {
        "schema_version": "autoresearch-loop-v1",
        "name": args.name,
        "slug": slug,
        "source_url_or_identifier": args.source_url,
        "local_path": location,
        "downloaded_by_script": downloaded,
        "license": args.license,
        "version": args.version,
        "description": args.description,
        "expected_use": args.expected_use,
        "checksum": checksum,
        "size_bytes": size_bytes,
        "synthetic": False,
        "registered_at_utc": utc_now(),
        "notes": args.notes,
    }
    path = root / "data" / "manifests" / f"{slug}.json"
    write_json(path, manifest)
    append_text(root / "records" / "DATA_LEDGER.md", f"| {args.name} | registered | `{location or args.source_url}` | {checksum or args.version} | {args.license} | {args.notes} |\n")
    print(f"Dataset manifest: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
