#!/usr/bin/env python3
"""Create the next discovery-proofs round and snapshot authoritative state."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from _common import (
    DiscoveryProofsError,
    load_problem_state,
    read_json,
    relative_posix,
    sha256_file,
    utc_now,
    write_json,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem-dir", type=Path, required=True)
    parser.add_argument("--round", type=int, dest="round_number")
    parser.add_argument("--discovery-teams", type=int)
    parser.add_argument("--critic-teams", type=int)
    parser.add_argument("--proposal-id", required=True)
    parser.add_argument("--force-beyond-budget", action="store_true")
    return parser.parse_args()


def snapshot(source: Path, destination: Path, problem_dir: Path) -> dict[str, str]:
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    return {
        "source": relative_posix(source, problem_dir),
        "snapshot": relative_posix(destination, problem_dir),
        "sha256": sha256_file(destination),
    }


def main() -> int:
    args = parse_args()
    try:
        problem_dir = args.problem_dir.resolve()
        state = load_problem_state(problem_dir)
        if state.get("pending_context_compactions"):
            raise DiscoveryProofsError(
                "review and acknowledge every end-of-round checkpoint before launching a new round: "
                + str(state["pending_context_compactions"])
            )
        proposal_registry_path = problem_dir / "portfolio" / "round_proposals.json"
        proposal_registry = read_json(proposal_registry_path, expected_type=dict)
        proposal = next(
            (item for item in proposal_registry.get("proposals", []) if item.get("proposal_id") == args.proposal_id),
            None,
        )
        if proposal is None:
            raise DiscoveryProofsError(f"unknown round proposal: {args.proposal_id}")
        if proposal.get("status") != "selected" or not proposal.get("selection"):
            raise DiscoveryProofsError("rounds may start only from an independently reviewed, selected proposal")
        if proposal.get("launched_round") is not None:
            raise DiscoveryProofsError("selected proposal has already launched a round")
        goal_history = read_json(problem_dir / "contract" / "goal_history.json", expected_type=dict)
        goal_hash = sha256_file(problem_dir / "contract" / "GOAL.md")
        if proposal.get("goal_version") != goal_history.get("current_version") or proposal.get("goal_sha256") != goal_hash:
            raise DiscoveryProofsError("selected proposal is stale relative to the current goal")
        active_rounds = [int(value) for value in state.get("active_rounds", [])]
        compared_rounds = {
            int(item.get("round"))
            for item in proposal.get("active_round_comparisons", [])
            if isinstance(item, dict) and item.get("round") is not None
        }
        if set(active_rounds) - compared_rounds:
            raise DiscoveryProofsError(
                f"portfolio changed after selection; revise the proposal to compare active rounds {sorted(set(active_rounds) - compared_rounds)}"
            )
        for active_number in active_rounds:
            active_manifest = read_json(
                problem_dir / "rounds" / f"round-{active_number:03d}" / "round_manifest.json",
                expected_type=dict,
            )
            if active_manifest.get("primary_family_id") == proposal.get("primary_family_id"):
                raise DiscoveryProofsError(
                    "an active round now owns this primary mechanism; add the variant there or reselect a distinct proposal"
                )
        number = args.round_number or int(state["current_round"]) + 1
        if number != int(state["current_round"]) + 1:
            raise DiscoveryProofsError(
                f"round must be the next sequential number: {int(state['current_round']) + 1}"
            )
        if number > int(state["max_rounds"]) and not args.force_beyond_budget:
            raise DiscoveryProofsError(
                "round budget reached; use --force-beyond-budget only after recording a new mechanism"
            )
        defaults = {
            "focused": (4, 2),
            "standard": (6, 3),
            "deep": (8, 5),
        }
        default_discovery, default_critics = defaults[state["profile"]]
        allocation_policy = state.get("allocation_policy", "legacy-v1")
        if allocation_policy == "adaptive-v1":
            default_discovery, default_critics = 2, 2
        discovery_teams = args.discovery_teams if args.discovery_teams is not None else default_discovery
        critic_teams = args.critic_teams if args.critic_teams is not None else default_critics
        minimum_discovery = 2 if allocation_policy == "adaptive-v1" else 4
        if discovery_teams < minimum_discovery:
            raise DiscoveryProofsError(f"this programme requires at least {minimum_discovery} independent discovery teams")
        if critic_teams < 2:
            raise DiscoveryProofsError("a round must provision at least two critic teams")

        round_dir = problem_dir / "rounds" / f"round-{number:03d}"
        if round_dir.exists():
            raise DiscoveryProofsError(f"round already exists: {round_dir}")
        relative_dirs = [
            "input",
            "00-literature/assignments",
            "00-literature/teams",
            "01-discovery/assignments",
            "01-discovery/teams",
            "01-discovery/01-free-exploration",
            "01-discovery/02-mechanism-extraction",
            "01-discovery/03-statement-crystallization",
            "01-discovery/cross-pollination/incoming",
            "01-discovery/cross-pollination/outgoing",
            "02-conjecture/evaluations",
            "02-conjecture/counterexamples",
            "03-proof/statements",
            "03-proof/cross-pollination",
            "04-critique/statements",
            "04-critique/source-audits",
            "04-critique/fresh",
            "05-synthesis",
            "formal",
            "compute",
            "gate",
            "logs",
        ]
        for relative in relative_dirs:
            (round_dir / relative).mkdir(parents=True, exist_ok=True)

        source_paths = [
            problem_dir / state["problem_source"],
            problem_dir / "contract" / "PROBLEM_CONTRACT.md",
            problem_dir / "contract" / "GOAL.md",
            problem_dir / "contract" / "goal_history.json",
            problem_dir / "contract" / "success_criteria.json",
            problem_dir / "context" / "notation.tex",
            problem_dir / "portfolio" / "approach_registry.json",
            problem_dir / "portfolio" / "statement_registry.json",
            problem_dir / "portfolio" / "dependency_graph.json",
            problem_dir / "portfolio" / "round_proposals.json",
            problem_dir / "portfolio" / "cross_pollination_registry.json",
            problem_dir / "literature" / "arxiv" / "manifest.json",
            problem_dir / "literature" / "theorem_source_map.json",
        ]
        snapshots: list[dict[str, str]] = []
        for source in source_paths:
            if not source.is_file():
                raise DiscoveryProofsError(f"missing authoritative input: {source}")
            destination = round_dir / "input" / source.relative_to(problem_dir)
            snapshots.append(snapshot(source, destination, problem_dir))

        now = utc_now()
        selected_proposal_path = round_dir / "input" / "selected_round_proposal.json"
        write_json(selected_proposal_path, proposal)
        snapshots.append(
            {
                "source": "portfolio/round_proposals.json#" + args.proposal_id,
                "snapshot": relative_posix(selected_proposal_path, problem_dir),
                "sha256": sha256_file(selected_proposal_path),
            }
        )
        manifest = {
            "schema_version": 2,
            "problem_id": state["problem_id"],
            "round": number,
            "profile": state["profile"],
            "status": "created",
            "proposal_id": args.proposal_id,
            "proposal_sha256": proposal.get("proposal_sha256"),
            "goal_version": proposal.get("goal_version"),
            "goal_sha256": proposal.get("goal_sha256"),
            "primary_family_id": proposal.get("primary_family_id"),
            "internal_variants": proposal.get("internal_variants", []),
            "literature_exposure_plan": proposal.get("literature_exposure_plan"),
            "cross_pollination_objects": proposal.get("cross_pollination_objects", []),
            "mathematical_milestones": proposal.get("mathematical_milestones", []),
            "kill_criteria": proposal.get("kill_criteria", []),
            "negative_result_value": proposal.get("negative_result_value"),
            "milestone_reviews": [],
            "resource_status": "initial",
            "next_checkpoint_trigger": proposal.get("mathematical_milestones", [None])[0],
            "orchestrator": {
                "name": proposal["orchestrator"]["name"],
                "field_match": proposal["orchestrator"]["field_match"],
                "model_tier": "inherited",
            },
            "round_remit": proposal["round_remit"],
            "resource_envelope": proposal["resource_envelope"],
            "grace_period": proposal["grace_period"],
            "relevance_status": "active",
            "closure_reason": None,
            "context_compaction": None,
            "allocation_policy": allocation_policy,
            "created_at": now,
            "discovery_team_capacity": discovery_teams,
            "critic_team_capacity": critic_teams,
            "round_granularity": "one_primary_mechanism_with_internal_variants",
            "blind_discovery": True,
            "favored_route_disclosed_to_independent_teams": False,
            "allocations": [],
            "source_snapshots": snapshots,
            "phase_status": {
                "literature": "pending",
                "discovery": "pending",
                "conjecture": "pending",
                "proof": "pending",
                "critique": "pending",
                "synthesis": "pending",
            },
        }
        write_json(round_dir / "round_manifest.json", manifest)

        proposal["status"] = "launched"
        proposal["launched_round"] = number
        proposal["launched_at"] = now
        proposal_registry.setdefault("history", []).append(
            {"at": now, "action": "proposal_launched", "proposal_id": args.proposal_id, "round": number}
        )
        proposal_registry["updated_at"] = now
        write_json(proposal_registry_path, proposal_registry)

        state["current_round"] = number
        if number not in state.setdefault("active_rounds", []):
            state["active_rounds"].append(number)
        state["status"] = "rounds_active"
        state["updated_at"] = now
        write_json(problem_dir / "state.json", state)
        print(round_dir)
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
