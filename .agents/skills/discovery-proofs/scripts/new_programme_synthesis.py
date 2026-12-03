#!/usr/bin/env python3
"""Initialize the independently audited root-level programme synthesis capsule."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from _common import DiscoveryProofsError, load_problem_state, replace_tokens, utc_now, write_json, atomic_write_text
from maintain_root_synthesis import verify_root_input_manifest


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem-dir", type=Path, required=True)
    parser.add_argument("--canonical-author", required=True)
    parser.add_argument("--author-team", action="append", required=True)
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        problem_dir = args.problem_dir.resolve()
        state = load_problem_state(problem_dir)
        if state.get("active_rounds"):
            raise DiscoveryProofsError(
                "close all active rounds before creating the programme synthesis"
            )
        if state.get("pending_context_compactions"):
            raise DiscoveryProofsError(
                "review and acknowledge every end-of-round checkpoint before creating the programme synthesis"
            )
        teams = list(dict.fromkeys(args.author_team))
        if len(teams) < 2:
            raise DiscoveryProofsError("programme synthesis requires at least two independent author teams")
        root = problem_dir / "programme-synthesis"
        canonical = root / "canonical"
        metadata_path = canonical / "canonical.json"
        if metadata_path.exists() and not args.force:
            raise DiscoveryProofsError("programme synthesis capsule already exists")
        root_inputs = verify_root_input_manifest(problem_dir)
        skill_dir = Path(__file__).resolve().parents[1]
        templates = skill_dir / "assets" / "templates"
        template = (templates / "root_synthesis.tex").read_text(encoding="utf-8")
        tex = replace_tokens(
            template,
            {
                "TITLE": state["title"],
                "ROOT_AGENT_NAME": args.canonical_author,
                "DATE": utc_now()[:10],
            },
        )
        atomic_write_text(canonical / "synthesis.tex", tex)
        shutil.copy2(problem_dir / "output" / "references.bib", canonical / "references.bib")
        write_json(
            canonical / "claim_ledger.json",
            {"schema_version": 1, "canonical_synthesis_hash": None, "claims": [], "updated_at": utc_now()},
        )
        write_json(
            canonical / "source_scope.json",
            {"schema_version": 1, "canonical_synthesis_hash": None, "entries": [], "updated_at": utc_now()},
        )
        write_json(
            metadata_path,
            {
                "schema_version": 1,
                "canonical_author": args.canonical_author,
                "author_teams": teams,
                "frozen": False,
                "target_status": None,
                "synthesis_sha256": None,
                "input_hashes": {},
                "root_input_manifest_sha256": None,
                "root_input_set_sha256": None,
                "draft_root_input_manifest_sha256": root_inputs["sha256"],
                "draft_root_input_set_sha256": root_inputs["input_set_sha256"],
                "proof_coverage_manifest_sha256": None,
                "created_at": utc_now(),
            },
        )
        critic = replace_tokens(
            (templates / "programme_critic_report.tex").read_text(encoding="utf-8"),
            {"TITLE": state["title"], "CANONICAL_HASH": "UNFROZEN"},
        )
        fresh = replace_tokens(
            (templates / "programme_fresh_report.tex").read_text(encoding="utf-8"),
            {"TITLE": state["title"], "CANONICAL_HASH": "UNFROZEN"},
        )
        atomic_write_text(root / "critique" / "critic_report.tex", critic)
        atomic_write_text(root / "critique" / "fresh" / "fresh_report.tex", fresh)
        write_json(
            root / "critique" / "verdict.json",
            {
                "schema_version": 1,
                "canonical_synthesis_hash": None,
                "canonical_author": args.canonical_author,
                "author_teams": teams,
                "critic_teams": [],
                "consensus": "pending",
                "fresh_critic": "pending",
                "fresh_critic_agent": None,
                "fresh_critic_independent": False,
                "fatal_findings_open": [],
                "major_findings_open": [],
                "source_scope_passed": False,
                "claim_ledger_passed": False,
                "input_hashes": {},
                "updated_at": utc_now(),
            },
        )
        print(json.dumps({"programme_synthesis": str(root), "author_teams": teams}, indent=2))
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
