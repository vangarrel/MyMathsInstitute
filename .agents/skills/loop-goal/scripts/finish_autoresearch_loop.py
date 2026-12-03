#!/usr/bin/env python3
"""Finish an autoresearch loop, validate it, update index, and optionally commit."""
from __future__ import annotations

import argparse
from pathlib import Path

from _common import (
    append_index_md,
    append_text,
    collect_artifact_hashes,
    find_loop_dir,
    git_commit,
    git_state,
    read_json,
    update_html_index,
    utc_now,
    write_json,
)
from validate_autoresearch_loop import validate_loop


def main() -> int:
    ap = argparse.ArgumentParser(description="Finalize a loop manifest with verdict, metrics hashes, validation status, and optional git commit.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--loop", default="latest")
    ap.add_argument("--verdict", required=True, choices=["accept", "reject", "continue", "blocked"])
    ap.add_argument("--verification-status", required=True, choices=["pass", "fail", "blocked", "pending"])
    ap.add_argument("--result", required=True, help="One-sentence loop result.")
    ap.add_argument("--next-action", default="TBD")
    ap.add_argument("--resource-status", default=None, choices=["resolved", "pending", "blocked", "not_applicable"])
    ap.add_argument("--commit", action="store_true", help="Commit records/traces and small main-result indexes if git is available.")
    ap.add_argument("--no-strict-accept", action="store_true", help="Do not enforce accepted-loop evidence gates.")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    loop_dir = find_loop_dir(root, args.loop)
    manifest = read_json(loop_dir / "manifest.json", {})
    manifest["updated_at_utc"] = utc_now()
    manifest["ended_at_utc"] = utc_now()
    manifest["verdict"] = args.verdict
    manifest["verification_status"] = args.verification_status
    if args.resource_status:
        manifest["resource_resolution_status"] = args.resource_status
    manifest["artifact_hashes"] = collect_artifact_hashes(loop_dir)
    manifest["end_git_commit"] = git_state(root).get("commit")

    append_text(loop_dir / "loop.md", f"\n## Finish Record - {utc_now()}\n\nResult: {args.result}\n\nVerdict: {args.verdict}\n\nVerification status: {args.verification_status}\n\nNext action: {args.next_action}\n")
    write_json(loop_dir / "manifest.json", manifest)

    ok, messages = validate_loop(loop_dir, strict_accept=not args.no_strict_accept)
    manifest["validation_status"] = "pass" if ok else "fail"
    manifest["validation_messages"] = messages
    write_json(loop_dir / "manifest.json", manifest)
    append_index_md(root, loop_dir, manifest.get("title", loop_dir.name), args.verdict)
    update_html_index(root)

    if args.commit:
        msg = f"Loop {int(manifest.get('loop_number', 0)):04d} {args.verdict}: {manifest.get('slug', loop_dir.name)}"
        ok_commit, commit_msg = git_commit(root, msg, [root / "records", loop_dir, root / "results" / "index.json", root / "results" / "current"])
        manifest["commit_status"] = "committed" if ok_commit else "blocked"
        manifest["commit_message"] = commit_msg.strip()
        manifest["end_git_commit"] = git_state(root).get("commit")
        write_json(loop_dir / "manifest.json", manifest)
        update_html_index(root)
        ok_meta, meta_msg = git_commit(root, f"Loop {int(manifest.get('loop_number', 0)):04d} metadata: commit state", [loop_dir / "manifest.json", root / "records" / "index.html"])
        if not ok_commit and commit_msg:
            print(commit_msg.strip())
        if not ok_meta and meta_msg and "nothing to commit" not in meta_msg:
            print(meta_msg.strip())

    print(f"Finished {loop_dir}")
    print(f"Validation: {'PASS' if ok else 'FAIL'}")
    for msg in messages:
        print(f"  - {msg}")
    print(f"HTML index: {root / 'records' / 'index.html'}")
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
