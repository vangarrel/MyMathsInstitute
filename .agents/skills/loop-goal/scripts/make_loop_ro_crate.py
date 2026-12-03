#!/usr/bin/env python3
"""Create lightweight RO-Crate-style metadata for a loop folder."""
from __future__ import annotations

import argparse
from pathlib import Path

from _common import find_loop_dir, read_json, relative_to_root, sha256_file, utc_now, write_json


def main() -> int:
    ap = argparse.ArgumentParser(description="Write ro-crate-metadata.json for a loop trace.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--loop", default="latest")
    ap.add_argument("--max-mb", type=float, default=100.0)
    args = ap.parse_args()
    root = Path(args.root).resolve()
    loop_dir = find_loop_dir(root, args.loop)
    manifest = read_json(loop_dir / "manifest.json", {})
    max_bytes = int(args.max_mb * 1024 * 1024)
    entities = []
    for p in sorted([x for x in loop_dir.rglob("*") if x.is_file()]):
        rel = relative_to_root(root, p)
        item = {"@id": rel, "@type": "File", "name": p.name, "contentSize": p.stat().st_size}
        if p.stat().st_size <= max_bytes:
            item["sha256"] = sha256_file(p)
        entities.append(item)
    crate = {
        "@context": "https://w3id.org/ro/crate/1.1/context",
        "@graph": [
            {"@id": "./", "@type": "Dataset", "name": f"Autoresearch trace {loop_dir.name}", "datePublished": utc_now(), "about": manifest.get("target_condition"), "hasPart": [{"@id": e["@id"]} for e in entities]},
            *entities,
        ],
    }
    out = loop_dir / "ro-crate-metadata.json"
    write_json(out, crate)
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
