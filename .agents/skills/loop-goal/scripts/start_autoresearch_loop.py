#!/usr/bin/env python3
"""Start the next numbered autoresearch loop and create its trace folder."""
from __future__ import annotations

import argparse
from pathlib import Path

from _common import (
    SCHEMA_VERSION,
    active_contract_text,
    append_index_md,
    create_loop_scaffold,
    ensure_root_scaffold,
    git_state,
    next_loop_number,
    sha256_text,
    slugify,
    update_html_index,
    utc_now,
)


def parse_bool(text: str) -> bool:
    return str(text).lower() not in {"0", "false", "no", "n", "off"}


def main() -> int:
    ap = argparse.ArgumentParser(description="Create the next traces/loop_NNNN_slug folder with required records.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--title", required=True, help="Short loop title.")
    ap.add_argument("--target-condition", required=True, help="Metric, condition, or claim targeted by this loop.")
    ap.add_argument("--hypothesis", required=True, help="One concrete, testable hypothesis.")
    ap.add_argument("--run-scale", default="pilot", choices=["smoke", "pilot", "full", "analysis", "literature", "theory", "blocked"], help="Scale of planned work.")
    ap.add_argument("--full-run-required", default="true", help="true/false. Accepted loops normally require true except initialization or explicitly bounded analysis.")
    ap.add_argument("--parent-loop", default=None, help="Optional parent loop number or folder.")
    ap.add_argument("--required-role", action="append", default=[], help="Required subagent role. Repeat as needed.")
    ap.add_argument("--description", default=None, help="Visible _description filename body. Defaults to title.")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    ensure_root_scaffold(root)
    contract_text = active_contract_text(root)
    number = next_loop_number(root)
    slug = slugify(args.title)
    loop_dir = root / "traces" / f"loop_{number:04d}_{slug}"
    state = git_state(root)
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "loop_number": number,
        "title": args.title,
        "slug": slug,
        "created_at_utc": utc_now(),
        "started_at_utc": utc_now(),
        "updated_at_utc": utc_now(),
        "ended_at_utc": None,
        "parent_loop": args.parent_loop,
        "goal_contract_hash": sha256_text(contract_text),
        "start_git_commit": state.get("commit"),
        "start_git_dirty": state.get("dirty"),
        "run_scale": args.run_scale,
        "full_run_required": parse_bool(args.full_run_required),
        "target_condition": args.target_condition,
        "hypothesis": args.hypothesis,
        "subagents_required": args.required_role or ["reference-explorer", "critic-reviewer"],
        "subagents_used": [],
        "resource_resolution_status": "pending",
        "verification_status": "pending",
        "verdict": "pending",
        "end_git_commit": None,
        "commit_status": "pending",
        "artifact_hashes": {},
    }
    create_loop_scaffold(loop_dir, args.description or args.title, manifest, contract_text)
    append_index_md(root, loop_dir, args.title, "started")
    update_html_index(root)
    print(f"Started Loop {number}: {loop_dir}")
    print(f"Fill loop records, metrics, evidence, resource_log, reviewer_log, and verification before finish.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
