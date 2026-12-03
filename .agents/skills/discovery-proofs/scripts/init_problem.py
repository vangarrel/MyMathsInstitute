#!/usr/bin/env python3
"""Initialize a durable discovery-proofs mathematical problem workspace."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from _common import (
    DiscoveryProofsError,
    PROBLEM_ID_RE,
    atomic_write_text,
    replace_tokens,
    sha256_file,
    utc_now,
    write_json,
)
from maintain_root_synthesis import initialize_root_synthesis_state

PROFILE = {
    "focused": {"max_rounds": 3, "initial_families": 4, "max_family_share": 0.40},
    "standard": {"max_rounds": 6, "initial_families": 6, "max_family_share": 0.40},
    "deep": {"max_rounds": 12, "initial_families": 8, "max_family_share": 0.40},
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("discovery-proofs/problems"))
    parser.add_argument("--problem-id", required=True)
    parser.add_argument("--title", required=True)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--problem-file", type=Path)
    source.add_argument("--problem-text")
    parser.add_argument("--profile", choices=tuple(PROFILE), default="standard")
    parser.add_argument("--max-rounds", type=int)
    parser.add_argument("--root-agent-name", required=True)
    parser.add_argument("--root-field", required=True)
    parser.add_argument("--root-model", default="inherited")
    parser.add_argument("--root-reasoning-effort", default="inherited")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if not PROBLEM_ID_RE.fullmatch(args.problem_id):
            raise DiscoveryProofsError(
                "--problem-id must contain lowercase letters, digits, and single hyphens"
            )
        config = dict(PROFILE[args.profile])
        if args.max_rounds is not None:
            if args.max_rounds < 1:
                raise DiscoveryProofsError("--max-rounds must be positive")
            config["max_rounds"] = args.max_rounds

        problem_dir = args.root.resolve() / args.problem_id
        if problem_dir.exists() and any(problem_dir.iterdir()):
            raise DiscoveryProofsError(f"refusing to overwrite non-empty workspace: {problem_dir}")

        skill_dir = Path(__file__).resolve().parents[1]
        templates = skill_dir / "assets" / "templates"
        directories = [
            "contract",
            "contract/goals",
            "context/user_material",
            "context/user_answers",
            "context/round-handoffs",
            "literature/arxiv",
            "literature/other",
            "portfolio",
            "rounds",
            "programme-synthesis/canonical/snapshots",
            "programme-synthesis/critique/fresh",
            "programme-synthesis/gate",
            "output/accepted",
            "output/round-syntheses",
            "output/synthesis",
            "output/solution",
            "best",
            "logs",
        ]
        for relative in directories:
            (problem_dir / relative).mkdir(parents=True, exist_ok=True)

        if args.problem_file:
            source = args.problem_file.resolve()
            if not source.is_file():
                raise DiscoveryProofsError(f"problem file does not exist: {source}")
            suffix = source.suffix.lower() if source.suffix.lower() in {".md", ".tex", ".txt"} else ".md"
            target = problem_dir / f"problem{suffix}"
            shutil.copy2(source, target)
        else:
            target = problem_dir / "problem.md"
            atomic_write_text(target, args.problem_text.rstrip() + "\n")

        now = utc_now()
        state = {
            "schema_version": 2,
            "problem_id": args.problem_id,
            "title": args.title,
            "problem_source": target.name,
            "status": "initialized",
            "current_round": 0,
            "active_rounds": [],
            "closed_rounds": [],
            "accepted_rounds": [],
            "pending_context_compactions": [],
            "context_compactions": [],
            "profile": args.profile,
            "allocation_policy": "adaptive-v1",
            "max_rounds": config["max_rounds"],
            "initial_approach_families": config["initial_families"],
            "max_family_discovery_share": config["max_family_share"],
            "target_solved": False,
            "goal_status": "active",
            "root_agent": {
                "working_name": args.root_agent_name,
                "field_match": args.root_field,
                "model": args.root_model,
                "reasoning_effort": args.root_reasoning_effort,
            },
            "created_at": now,
            "updated_at": now,
        }
        write_json(problem_dir / "state.json", state)

        contract_template = (templates / "PROBLEM_CONTRACT.md").read_text(encoding="utf-8")
        contract = replace_tokens(contract_template, {"PROBLEM_SOURCE": target.name})
        atomic_write_text(problem_dir / "contract" / "PROBLEM_CONTRACT.md", contract)
        goal_template = (templates / "GOAL.md").read_text(encoding="utf-8")
        goal = replace_tokens(
            goal_template,
            {
                "PROBLEM_SOURCE": target.name,
                "PROBLEM_SHA256": sha256_file(target),
                "ROOT_AGENT_NAME": args.root_agent_name,
                "ROOT_FIELD": args.root_field,
                "ROOT_MODEL": args.root_model,
                "ROOT_REASONING_EFFORT": args.root_reasoning_effort,
            },
        )
        atomic_write_text(problem_dir / "contract" / "GOAL.md", goal)
        atomic_write_text(problem_dir / "contract" / "goals" / "goal-v001.md", goal)
        goal_hash = sha256_file(problem_dir / "contract" / "GOAL.md")
        write_json(
            problem_dir / "contract" / "goal_history.json",
            {
                "schema_version": 1,
                "original_problem_source": target.name,
                "original_problem_sha256": sha256_file(target),
                "current_version": 1,
                "versions": [
                    {
                        "version": 1,
                        "status": "functional_or_provisional",
                        "goal_path": "contract/goals/goal-v001.md",
                        "goal_sha256": goal_hash,
                        "previous_version": None,
                        "previous_goal_sha256": None,
                        "relation_to_previous": "original_functional_formulation",
                        "relation_to_original_problem": "identity",
                        "alignment_argument": "Initial goal template is derived directly from the immutable original problem source.",
                        "bridge_statement_ids": [],
                        "material_change": False,
                        "user_confirmation": None,
                        "root_author": args.root_agent_name,
                        "independent_reviewer": None,
                        "alignment_status": "pending_root_review",
                        "user_confirmation_required": False,
                        "created_at": now,
                    }
                ],
            },
        )
        write_json(
            problem_dir / "contract" / "success_criteria.json",
            {
                "schema_version": 1,
                "complete_solution": [
                    "exact target statement",
                    "complete standalone proof",
                    "load-bearing source-scope audit",
                    "critic consensus accepts canonical hash",
                    "independent fresh critic accepts canonical hash",
                    "TeX compilation and strict deterministic gate pass",
                ],
                "admissible_progress": [
                    "verified proper dependency",
                    "verified counterexample or no-go theorem",
                    "verified meaningful special case with a documented target link",
                    "verified necessary or sufficient condition",
                    "verified adjacent structural theorem with a documented target link",
                ],
                "prohibited_completion_shortcuts": [
                    "equivalent-strength reduction without a new proof mechanism",
                    "numerical evidence for an unbounded theorem",
                    "citation without exact hypothesis and direction matching",
                    "author self-acceptance without independent criticism",
                ],
            },
        )
        shutil.copy2(templates / "notation.tex", problem_dir / "context" / "notation.tex")

        write_json(
            problem_dir / "portfolio" / "approach_registry.json",
            {
                "schema_version": 1,
                "problem_id": args.problem_id,
                "families": [],
                "history": [{"at": now, "action": "initialized"}],
            },
        )
        write_json(
            problem_dir / "portfolio" / "round_proposals.json",
            {
                "schema_version": 1,
                "problem_id": args.problem_id,
                "proposals": [],
                "history": [{"at": now, "action": "initialized"}],
            },
        )
        write_json(
            problem_dir / "portfolio" / "cross_pollination_registry.json",
            {
                "schema_version": 1,
                "problem_id": args.problem_id,
                "packets": [],
                "history": [{"at": now, "action": "initialized"}],
            },
        )
        write_json(
            problem_dir / "portfolio" / "statement_registry.json",
            {
                "schema_version": 1,
                "problem_id": args.problem_id,
                "statements": [],
                "history": [{"at": now, "action": "initialized"}],
            },
        )
        write_json(
            problem_dir / "portfolio" / "dependency_graph.json",
            {"schema_version": 1, "nodes": [], "edges": [], "updated_at": now},
        )
        shutil.copy2(templates / "frontier.md", problem_dir / "portfolio" / "frontier.md")
        atomic_write_text(
            problem_dir / "portfolio" / "blocked_routes.md",
            "# Blocked Approach Families\n\nNone at initialization.\n",
        )

        write_json(
            problem_dir / "literature" / "arxiv" / "manifest.json",
            {"schema_version": 1, "records": [], "updated_at": now},
        )
        atomic_write_text(
            problem_dir / "literature" / "search_log.md",
            "# Literature Search Log\n\nRecord query, date, agent, scope, sources inspected, and unresolved searches.\n",
        )
        write_json(
            problem_dir / "literature" / "theorem_source_map.json",
            {"schema_version": 1, "entries": [], "updated_at": now},
        )

        write_json(
            problem_dir / "output" / "manifest.json",
            {
                "schema_version": 1,
                "problem_id": args.problem_id,
                "title": args.title,
                "target_solved": False,
                "accepted": [],
                "round_syntheses": [],
                "synthesis": None,
                "programme_synthesis": None,
                "solution": None,
                "updated_at": now,
            },
        )
        shutil.copy2(templates / "references.bib", problem_dir / "output" / "references.bib")
        shutil.copy2(
            templates / "round-evaluations.md", problem_dir / "output" / "round-evaluations.md"
        )
        initialize_root_synthesis_state(problem_dir)
        print(problem_dir)
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
