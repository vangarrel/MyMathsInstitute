#!/usr/bin/env python3
"""Create an isolated proof-council workspace for one registered statement."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

from _common import (
    DiscoveryProofsError,
    STATEMENT_ID_RE,
    find_by_id,
    problem_dir_from_round,
    read_json,
    relative_posix,
    replace_tokens,
    tex_escape,
    utc_now,
    write_json,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem-dir", type=Path, required=True)
    parser.add_argument("--round-dir", type=Path, required=True)
    parser.add_argument("--statement-id", required=True)
    parser.add_argument("--author-teams", nargs="+", default=["team-A", "team-B"])
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def format_families(family_ids: list[str]) -> str:
    if not family_ids:
        return "None registered"
    return ", ".join(r"\texttt{" + tex_escape(value) + "}" for value in family_ids)


def main() -> int:
    args = parse_args()
    try:
        if not STATEMENT_ID_RE.fullmatch(args.statement_id):
            raise DiscoveryProofsError("statement ID must have form S0001")
        problem_dir = args.problem_dir.resolve()
        round_dir = args.round_dir.resolve()
        if problem_dir_from_round(round_dir) != problem_dir:
            raise DiscoveryProofsError("--round-dir does not belong to --problem-dir")
        registry_path = problem_dir / "portfolio" / "statement_registry.json"
        registry = read_json(registry_path, expected_type=dict)
        statement = find_by_id(registry.get("statements", []), "statement_id", args.statement_id)
        if statement.get("status") not in {"candidate", "plausible", "selected_for_proof", "proof_in_progress"}:
            raise DiscoveryProofsError(
                f"statement {args.statement_id} has incompatible status {statement.get('status')}"
            )

        statement_root = round_dir / "03-proof" / "statements" / args.statement_id
        critique_root = round_dir / "04-critique" / "statements" / args.statement_id
        if statement_root.exists() and any(statement_root.iterdir()) and not args.force:
            raise DiscoveryProofsError(f"proof capsule already exists: {statement_root}")
        if args.force and statement_root.exists():
            shutil.rmtree(statement_root)
        if args.force and critique_root.exists():
            shutil.rmtree(critique_root)

        canonical_dir = statement_root / "canonical"
        for team in args.author_teams:
            if not team or any(char in team for char in "/\\"):
                raise DiscoveryProofsError(f"invalid author-team name: {team!r}")
            for relative in ("independent", "verification", "jester"):
                (statement_root / "authors" / team / relative).mkdir(parents=True, exist_ok=True)
        (statement_root / "cross-pollination").mkdir(parents=True, exist_ok=True)
        (canonical_dir / "snapshots").mkdir(parents=True, exist_ok=True)
        for relative in ("continuity", "fresh", "source-audit", "formal", "compute"):
            (critique_root / relative).mkdir(parents=True, exist_ok=True)

        skill_dir = Path(__file__).resolve().parents[1]
        templates = skill_dir / "assets" / "templates"
        date = datetime.now(timezone.utc).date().isoformat()
        proof_template = (templates / "proof_capsule.tex").read_text(encoding="utf-8")
        proof = replace_tokens(
            proof_template,
            {
                "TITLE": tex_escape(statement["title"]),
                "DATE": date,
                "STATEMENT_ID": args.statement_id,
                "FAMILY_IDS": format_families(statement.get("family_ids", [])),
                "STATUS": r"Canonical mathematical text; acceptance is recorded by a matching hash-bound verdict",
                "THEOREM_NAME": tex_escape(statement["title"]),
                "EXACT_STATEMENT": statement["exact_statement_tex"],
                "DEFINITIONS": "@@DEFINITIONS@@",
                "DEPENDENCY_MAP": "@@DEPENDENCY_MAP@@",
                "PROOF_BODY": "@@PROOF_BODY@@",
                "BOUNDARY_CHECKS": "@@BOUNDARY_CHECKS@@",
                "SOURCE_SCOPE": "@@SOURCE_SCOPE@@",
                "PROGRESS_LINK": statement.get("progress_link") or "@@PROGRESS_LINK@@",
            },
        )
        (canonical_dir / "proof.tex").write_text(proof, encoding="utf-8")
        shutil.copy2(templates / "references.bib", canonical_dir / "references.bib")

        claim_ledger = {
            "schema_version": 1,
            "statement_id": args.statement_id,
            "canonical_proof_hash": None,
            "claims": [
                {
                    "claim_id": "C001",
                    "statement": statement["exact_statement_tex"],
                    "essential": True,
                    "dependencies": statement.get("dependency_ids", []),
                    "support_type": "proof",
                    "status": "unresolved",
                    "support_location": "proof.tex",
                    "independent_check": None,
                    "notes": "Replace or refine this top-level claim and add every load-bearing subclaim.",
                }
            ],
            "updated_at": utc_now(),
        }
        write_json(canonical_dir / "claim_ledger.json", claim_ledger)
        write_json(
            canonical_dir / "source_scope.json",
            {
                "schema_version": 1,
                "statement_id": args.statement_id,
                "canonical_proof_hash": None,
                "uses_external_sources": False,
                "entries": [],
                "updated_at": utc_now(),
            },
        )
        write_json(
            canonical_dir / "canonical.json",
            {
                "schema_version": 1,
                "statement_id": args.statement_id,
                "registered_statement_sha256": statement["exact_statement_sha256"],
                "proof_path": relative_posix(canonical_dir / "proof.tex", problem_dir),
                "references_path": relative_posix(canonical_dir / "references.bib", problem_dir),
                "proof_sha256": None,
                "audited_payload_sha256": None,
                "audited_payload_bytes": None,
                "references_sha256": None,
                "snapshot_path": None,
                "frozen": False,
                "frozen_at": None,
                "canonical_author": None,
                "author_teams": args.author_teams,
                "formal_required": False,
                "source_hashes": {},
                "created_at": utc_now(),
            },
        )

        critic_template = (templates / "critic_report.tex").read_text(encoding="utf-8")
        critic = replace_tokens(
            critic_template,
            {
                "STATEMENT_ID": args.statement_id,
                "DATE": date,
                "CANONICAL_HASH": "UNFROZEN",
                "THEOREM_AND_GRAPH": "@@THEOREM_AND_GRAPH@@",
                "TESTS": "@@TESTS@@",
                "FINDINGS": "@@FINDINGS@@",
                "SOURCE_AND_FORMAL": "@@SOURCE_AND_FORMAL@@",
                "CONSENSUS": "@@CONSENSUS@@",
                "FRESH_VERDICT": "@@FRESH_VERDICT@@",
            },
        )
        (critique_root / "critic_report.tex").write_text(critic, encoding="utf-8")
        write_json(
            critique_root / "verdict.json",
            {
                "schema_version": 1,
                "statement_id": args.statement_id,
                "canonical_proof_hash": None,
                "consensus": "pending",
                "consensus_chair": None,
                "fresh_critic": "pending",
                "fresh_critic_agent": None,
                "fresh_critic_independent": False,
                "canonical_author": None,
                "author_teams": args.author_teams,
                "critic_teams": [],
                "fatal_findings_open": [],
                "major_findings_open": [],
                "minor_findings_open": [],
                "source_scope_passed": False,
                "formal_requirements_passed": False,
                "source_hashes": {},
                "updated_at": utc_now(),
            },
        )

        old_status = statement.get("status")
        if old_status != "proof_in_progress":
            statement["status"] = "proof_in_progress"
            statement.setdefault("history", []).append(
                {
                    "at": utc_now(),
                    "action": "proof_capsule_created",
                    "round": int(round_dir.name.split("-")[-1]),
                    "from": old_status,
                    "to": "proof_in_progress",
                    "path": relative_posix(statement_root, problem_dir),
                }
            )
        proof_path = relative_posix(canonical_dir / "proof.tex", problem_dir)
        if proof_path not in statement.setdefault("proof_artifacts", []):
            statement["proof_artifacts"].append(proof_path)
        registry["updated_at"] = utc_now()
        write_json(registry_path, registry)

        result = {
            "statement_id": args.statement_id,
            "proof_root": str(statement_root),
            "canonical_proof": str(canonical_dir / "proof.tex"),
            "critic_report": str(critique_root / "critic_report.tex"),
            "author_teams": args.author_teams,
        }
        print(json.dumps(result, indent=2))
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
