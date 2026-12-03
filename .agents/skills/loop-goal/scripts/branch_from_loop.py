#!/usr/bin/env python3
"""Record a traceable branch idea from a loop without polluting the main path."""
from __future__ import annotations

import argparse
from pathlib import Path

from _common import ensure_dir, find_loop_dir, read_json, slugify, utc_now, write_json, write_text


def main() -> int:
    ap = argparse.ArgumentParser(description="Create a branch idea record inside traces/loop_NNNN_*/branches/.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--loop", default="latest")
    ap.add_argument("--title", required=True)
    ap.add_argument("--source", required=True, help="Where the idea came from: jester, critic, metric anomaly, literature, etc.")
    ap.add_argument("--hypothesis", required=True)
    ap.add_argument("--metric", required=True)
    ap.add_argument("--minimum-test", required=True)
    ap.add_argument("--rejection-gate", required=True)
    ap.add_argument("--rejoin-condition", default="Evidence beats current frontier or resolves a blocker.")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    loop_dir = find_loop_dir(root, args.loop)
    slug = slugify(args.title, 50)
    branch_dir = loop_dir / "branches" / slug
    ensure_dir(branch_dir)
    rec = {
        "schema_version": "autoresearch-loop-v1",
        "title": args.title,
        "source": args.source,
        "parent_loop": loop_dir.name,
        "hypothesis": args.hypothesis,
        "metric": args.metric,
        "minimum_test": args.minimum_test,
        "rejection_gate": args.rejection_gate,
        "rejoin_condition": args.rejoin_condition,
        "created_at_utc": utc_now(),
        "status": "queued",
    }
    write_json(branch_dir / "branch.json", rec)
    write_text(branch_dir / "README.md", f"# {args.title}\n\nSource: {args.source}\n\nHypothesis: {args.hypothesis}\n\nMetric: {args.metric}\n\nMinimum test: {args.minimum_test}\n\nRejection gate: {args.rejection_gate}\n\nRejoin condition: {args.rejoin_condition}\n", overwrite=True)
    manifest = read_json(loop_dir / "manifest.json", {})
    manifest.setdefault("branches", []).append({"title": args.title, "path": str(branch_dir.relative_to(root)), "status": "queued"})
    write_json(loop_dir / "manifest.json", manifest)
    print(branch_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
