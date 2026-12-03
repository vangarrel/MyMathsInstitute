#!/usr/bin/env python3
"""Initialize a domain-general autoresearch goal."""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import List

from _common import (
    SCHEMA_VERSION,
    active_contract_text,
    append_index_md,
    create_loop_scaffold,
    ensure_root_scaffold,
    git_commit,
    git_state,
    sha256_text,
    update_html_index,
    utc_now,
    write_json,
    write_simple_yaml,
    write_text,
)


def clean(items: List[str]) -> List[str]:
    return [x.strip() for x in items if x and x.strip()]


def main() -> int:
    ap = argparse.ArgumentParser(description="Initialize records/, data/, results/, and traces/loop_0000_initialization for an autoresearch goal.")
    ap.add_argument("--root", default=".", help="Repository or output root.")
    ap.add_argument("--goal", required=True, help="One-sentence goal.")
    ap.add_argument("--domain", default="general", help="Scientific or engineering domain.")
    ap.add_argument("--success", action="append", default=[], help="Success condition. Repeat as needed.")
    ap.add_argument("--metric", action="append", default=[], help="Direct metric definition. Repeat as needed.")
    ap.add_argument("--guardrail", action="append", default=[], help="Guardrail metric or condition. Repeat as needed.")
    ap.add_argument("--non-goal", action="append", default=[], help="Non-goal or forbidden shortcut. Repeat as needed.")
    ap.add_argument("--full-run", required=True, help="Definition of full run or final proof. Smoke runs cannot override this.")
    ap.add_argument("--verification", required=True, help="Strongest planned direct verification.")
    ap.add_argument("--allowed-data", action="append", default=[], help="Allowed real data or evidence source. Repeat as needed.")
    ap.add_argument("--expected-artifact", action="append", default=[], help="Expected final artifact. Repeat as needed.")
    ap.add_argument("--assumption", action="append", default=[], help="Provisional assumption if user context is missing.")
    ap.add_argument("--no-gitignore", action="store_true", help="Do not append the autoresearch .gitignore snippet.")
    ap.add_argument("--commit", action="store_true", help="Commit initialized records if git is available.")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    ensure_root_scaffold(root, write_gitignore=not args.no_gitignore)

    contract = {
        "schema_version": SCHEMA_VERSION,
        "goal": args.goal,
        "domain": args.domain,
        "created_at_utc": utc_now(),
        "status": "active",
        "success_conditions": clean(args.success),
        "direct_metrics": clean(args.metric),
        "guardrail_metrics": clean(args.guardrail),
        "non_goals": clean(args.non_goal),
        "full_run_gate": args.full_run,
        "verification_method": args.verification,
        "allowed_real_data_or_evidence": clean(args.allowed_data),
        "expected_artifacts": clean(args.expected_artifact),
        "synthetic_data_allowed": False,
        "resource_resolution_rule": "Missing datasets, papers, APIs, or tools trigger resource-resolution loops before declaring a blocker.",
        "compute_rule": "Use GPU or other accelerator when available and materially beneficial; record compute_profile.json.",
        "provisional_assumptions": clean(args.assumption),
    }
    contract_path = root / "records" / "ACTIVE_CONTRACT.yaml"
    write_simple_yaml(contract_path, contract)
    contract_text = contract_path.read_text(encoding="utf-8")

    write_text(root / "records" / "TODO.md", "# Active TODO\n\n- [ ] Run Loop 1 against the first measurable condition.\n", overwrite=True)
    write_text(root / "records" / "FRONTIER.md", f"# Frontier\n\nCurrent goal: {args.goal}\n\nNo accepted research loop yet.\n", overwrite=True)

    state = git_state(root)
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "loop_number": 0,
        "title": "Initialization contract",
        "slug": "initialization",
        "created_at_utc": utc_now(),
        "started_at_utc": utc_now(),
        "updated_at_utc": utc_now(),
        "ended_at_utc": utc_now(),
        "parent_loop": None,
        "goal_contract_hash": sha256_text(contract_text),
        "start_git_commit": state.get("commit"),
        "start_git_dirty": state.get("dirty"),
        "run_scale": "initialization",
        "full_run_required": False,
        "target_condition": "Create active goal contract, root data/results areas, and trace scaffold.",
        "hypothesis": "A script-generated scaffold makes later loops measurable, repeatable, and auditable.",
        "subagents_required": [],
        "subagents_used": [],
        "resource_resolution_status": "not_applicable",
        "verification_status": "pass",
        "verdict": "accept",
        "end_git_commit": None,
        "commit_status": "pending" if args.commit else "not_requested",
        "artifact_hashes": {},
    }
    loop_dir = root / "traces" / "loop_0000_initialization"
    create_loop_scaffold(loop_dir, "initialization contract", manifest, contract_text)
    write_text(loop_dir / "verification.md", "# Verification\n\nStatus: pass\n\nInitialized records, root data/results folders, active contract, and loop trace scaffold.\n", overwrite=True)
    append_index_md(root, loop_dir, "Initialization contract", "accept")
    update_html_index(root)

    if args.commit:
        ok, msg = git_commit(root, "Loop 0000 accept: initialization contract", [root / "records", root / "traces", root / "data" / "README.md", root / "results" / "README.md", root / "results" / "index.json", root / ".gitignore"])
        manifest["commit_status"] = "committed" if ok else "blocked"
        manifest["commit_message"] = msg.strip()
        end_state = git_state(root)
        manifest["end_git_commit"] = end_state.get("commit")
        write_json(loop_dir / "manifest.json", manifest)
        update_html_index(root)
        ok2, msg2 = git_commit(root, "Loop 0000 metadata: commit state", [loop_dir / "manifest.json", root / "records" / "index.html"])
        if not ok and msg:
            print(msg.strip())
        if not ok2 and msg2 and "nothing to commit" not in msg2:
            print(msg2.strip())

    print(f"Initialized autoresearch goal at {root}")
    print(f"Active contract: {contract_path}")
    print(f"Initialization trace: {loop_dir}")
    print(f"HTML index: {root / 'records' / 'index.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
