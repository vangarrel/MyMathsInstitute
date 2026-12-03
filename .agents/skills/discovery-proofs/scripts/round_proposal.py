#!/usr/bin/env python3
"""Register, independently review, and select one-mechanism round proposals."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from _common import (
    DiscoveryProofsError,
    find_by_id,
    load_problem_state,
    read_json,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
)

PROPOSAL_RE = re.compile(r"^RP\d{4,}$")
VARIANT_RE = re.compile(r"^V\d{2,}$")
REQUIRED_TEXT = (
    "title",
    "mechanism",
    "distinguishing_feature",
    "target_link",
    "round_remit",
    "resource_envelope",
    "grace_period",
    "negative_result_value",
)
REQUIRED_LISTS = (
    "first_tests",
    "falsification_tests",
    "kill_criteria",
    "expected_artifacts",
    "mathematical_milestones",
    "internal_variants",
    "cross_pollination_objects",
)


def registry_path(problem_dir: Path) -> Path:
    return problem_dir / "portfolio" / "round_proposals.json"


def payload_hash(proposal: dict[str, Any]) -> str:
    ignored = {
        "proposal_id",
        "status",
        "endorsements",
        "selection",
        "launched_round",
        "created_at",
        "updated_at",
        "proposal_sha256",
    }
    payload = {key: proposal[key] for key in sorted(proposal) if key not in ignored}
    return sha256_text(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False))


def current_goal(problem_dir: Path) -> tuple[int, str]:
    history = read_json(problem_dir / "contract" / "goal_history.json", expected_type=dict)
    version = int(history.get("current_version", 0))
    digest = sha256_file(problem_dir / "contract" / "GOAL.md")
    versions = {int(entry.get("version", -1)): entry for entry in history.get("versions", [])}
    recorded = versions.get(version, {}).get("goal_sha256")
    if recorded != digest:
        raise DiscoveryProofsError("current GOAL.md is not hash-bound to goal_history.json")
    return version, digest


def validate_core(problem_dir: Path, data: dict[str, Any]) -> None:
    missing = [key for key in REQUIRED_TEXT if len(str(data.get(key, "")).strip()) < 8]
    if missing:
        raise DiscoveryProofsError(f"round proposal lacks concrete text fields: {missing}")
    if not re.fullmatch(r"F\d{4,}", str(data.get("primary_family_id", ""))):
        raise DiscoveryProofsError("round proposal requires a primary family ID of the form F0001")
    empty = [key for key in REQUIRED_LISTS if not isinstance(data.get(key), list) or not data[key]]
    if empty:
        raise DiscoveryProofsError(f"round proposal lacks nonempty lists: {empty}")
    variants = data["internal_variants"]
    if len(variants) < 2:
        raise DiscoveryProofsError("one mechanism must be tested through at least two internal variants")
    ids = [str(item.get("variant_id", "")) for item in variants if isinstance(item, dict)]
    if len(ids) != len(variants) or len(set(ids)) != len(ids) or not all(VARIANT_RE.fullmatch(value) for value in ids):
        raise DiscoveryProofsError("internal variants need unique IDs of the form V01")
    for item in variants:
        for field in ("name", "distinguishing_feature", "first_test", "kill_test"):
            if len(str(item.get(field, "")).strip()) < 5:
                raise DiscoveryProofsError(f"variant {item.get('variant_id')} lacks {field}")
    orchestrator = data.get("orchestrator")
    if not isinstance(orchestrator, dict) or any(
        len(str(orchestrator.get(field, "")).strip()) < 3 for field in ("name", "field_match")
    ):
        raise DiscoveryProofsError("proposal requires a named, field-matched round orchestrator")
    exposure = data.get("literature_exposure_plan")
    if not isinstance(exposure, dict):
        raise DiscoveryProofsError("proposal requires a literature_exposure_plan")
    for field in ("baseline_scope", "release_checkpoint"):
        if len(str(exposure.get(field, "")).strip()) < 8:
            raise DiscoveryProofsError(f"literature exposure plan lacks {field}")
    if not exposure.get("blind_teams") or not exposure.get("full_literature_teams"):
        raise DiscoveryProofsError("literature plan must preserve both blind and source-informed teams")
    approach = read_json(problem_dir / "portfolio" / "approach_registry.json", expected_type=dict)
    family = find_by_id(approach.get("families", []), "family_id", data["primary_family_id"])
    if family.get("status") not in {"active", "promising", "solved"} or family.get("new_mechanism_required"):
        raise DiscoveryProofsError("primary approach family is not currently allocatable")
    statement_ids = set(data.get("target_statement_ids", []))
    known = {
        entry.get("statement_id")
        for entry in read_json(
            problem_dir / "portfolio" / "statement_registry.json", expected_type=dict
        ).get("statements", [])
    }
    if statement_ids - known:
        raise DiscoveryProofsError(f"proposal cites unknown target statements: {sorted(statement_ids - known)}")


def cmd_new(args: argparse.Namespace) -> dict[str, Any]:
    problem_dir = args.problem_dir.resolve()
    load_problem_state(problem_dir)
    source = args.proposal_file.resolve()
    data = read_json(source, expected_type=dict)
    validate_core(problem_dir, data)
    registry = read_json(registry_path(problem_dir), expected_type=dict)
    proposals = registry.setdefault("proposals", [])
    number = max([int(str(p.get("proposal_id", "RP0000"))[2:]) for p in proposals] or [0]) + 1
    version, digest = current_goal(problem_dir)
    proposal = dict(data)
    proposal.update(
        {
            "proposal_id": f"RP{number:04d}",
            "goal_version": version,
            "goal_sha256": digest,
            "status": "proposed",
            "endorsements": [],
            "selection": None,
            "launched_round": None,
            "created_at": utc_now(),
        }
    )
    proposal["proposal_sha256"] = payload_hash(proposal)
    proposals.append(proposal)
    registry.setdefault("history", []).append(
        {"at": utc_now(), "action": "proposal_registered", "proposal_id": proposal["proposal_id"]}
    )
    registry["updated_at"] = utc_now()
    write_json(registry_path(problem_dir), registry)
    return proposal


def cmd_endorse(args: argparse.Namespace) -> dict[str, Any]:
    problem_dir = args.problem_dir.resolve()
    registry = read_json(registry_path(problem_dir), expected_type=dict)
    proposal = find_by_id(registry.get("proposals", []), "proposal_id", args.proposal_id)
    if proposal.get("status") not in {"proposed", "reviewed"}:
        raise DiscoveryProofsError("only an unselected proposal can receive endorsements")
    if args.agent == (proposal.get("orchestrator") or {}).get("name"):
        raise DiscoveryProofsError("the round orchestrator may not independently endorse the proposal")
    endorsements = proposal.setdefault("endorsements", [])
    if any(item.get("agent") == args.agent and item.get("kind") == args.kind for item in endorsements):
        raise DiscoveryProofsError("this agent already supplied that endorsement kind")
    record = {
        "kind": args.kind,
        "verdict": args.verdict,
        "agent": args.agent,
        "reason": args.reason.strip(),
        "at": utc_now(),
    }
    if len(record["reason"]) < 20:
        raise DiscoveryProofsError("endorsement reason must give a concrete mathematical assessment")
    endorsements.append(record)
    proposal["status"] = "reviewed"
    proposal["updated_at"] = utc_now()
    registry.setdefault("history", []).append(
        {"at": utc_now(), "action": "proposal_endorsed", "proposal_id": args.proposal_id, "kind": args.kind, "agent": args.agent}
    )
    registry["updated_at"] = utc_now()
    write_json(registry_path(problem_dir), registry)
    return proposal


def cmd_select(args: argparse.Namespace) -> dict[str, Any]:
    problem_dir = args.problem_dir.resolve()
    state = load_problem_state(problem_dir)
    registry = read_json(registry_path(problem_dir), expected_type=dict)
    proposal = find_by_id(registry.get("proposals", []), "proposal_id", args.proposal_id)
    if proposal.get("status") != "reviewed":
        raise DiscoveryProofsError("proposal must be independently reviewed before selection")
    validate_core(problem_dir, proposal)
    version, digest = current_goal(problem_dir)
    if proposal.get("goal_version") != version or proposal.get("goal_sha256") != digest:
        raise DiscoveryProofsError("proposal targets a stale goal version; revise and re-review it")
    if proposal.get("proposal_sha256") != payload_hash(proposal):
        raise DiscoveryProofsError("proposal content changed after registration")
    positive = [item for item in proposal.get("endorsements", []) if item.get("verdict") == "endorse"]
    by_kind = {item.get("kind"): item for item in positive}
    if set(by_kind) != {"relevance", "novelty"}:
        raise DiscoveryProofsError("selection requires positive relevance and novelty endorsements")
    if len({by_kind["relevance"].get("agent"), by_kind["novelty"].get("agent")}) < 2:
        raise DiscoveryProofsError("relevance and novelty endorsements must come from distinct agents")
    active = [int(value) for value in state.get("active_rounds", [])]
    compared = {int(item.get("round")) for item in proposal.get("active_round_comparisons", []) if isinstance(item, dict) and item.get("round") is not None}
    if set(active) - compared:
        raise DiscoveryProofsError(f"proposal does not compare itself with active rounds {sorted(set(active) - compared)}")
    for comparison in proposal.get("active_round_comparisons", []):
        if int(comparison.get("round", -1)) not in active:
            continue
        for field in ("distinguishing_mechanism", "overlap_risk", "coordination_boundary"):
            if len(str(comparison.get(field, "")).strip()) < 12:
                raise DiscoveryProofsError(
                    f"active-round comparison for round {comparison.get('round')} lacks {field}"
                )
    for number in active:
        manifest = read_json(problem_dir / "rounds" / f"round-{number:03d}" / "round_manifest.json", expected_type=dict)
        if manifest.get("primary_family_id") == proposal.get("primary_family_id"):
            raise DiscoveryProofsError("an active round already owns this primary mechanism; use internal variants there")
    if len(args.reason.strip()) < 20:
        raise DiscoveryProofsError("selection reason must explain portfolio value and goal relevance")
    proposal["selection"] = {
        "selected_by": args.selected_by,
        "reason": args.reason.strip(),
        "goal_version": version,
        "goal_sha256": digest,
        "proposal_sha256": proposal["proposal_sha256"],
        "selected_at": utc_now(),
    }
    proposal["status"] = "selected"
    proposal["updated_at"] = utc_now()
    registry.setdefault("history", []).append(
        {"at": utc_now(), "action": "proposal_selected", "proposal_id": args.proposal_id, "selected_by": args.selected_by}
    )
    registry["updated_at"] = utc_now()
    write_json(registry_path(problem_dir), registry)
    return proposal


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    new = sub.add_parser("new")
    new.add_argument("--problem-dir", type=Path, required=True)
    new.add_argument("--proposal-file", type=Path, required=True)
    new.set_defaults(func=cmd_new)
    endorse = sub.add_parser("endorse")
    endorse.add_argument("--problem-dir", type=Path, required=True)
    endorse.add_argument("--proposal-id", required=True)
    endorse.add_argument("--kind", choices=("relevance", "novelty"), required=True)
    endorse.add_argument("--verdict", choices=("endorse", "reject"), required=True)
    endorse.add_argument("--agent", required=True)
    endorse.add_argument("--reason", required=True)
    endorse.set_defaults(func=cmd_endorse)
    select = sub.add_parser("select")
    select.add_argument("--problem-dir", type=Path, required=True)
    select.add_argument("--proposal-id", required=True)
    select.add_argument("--selected-by", required=True)
    select.add_argument("--reason", required=True)
    select.set_defaults(func=cmd_select)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if hasattr(args, "proposal_id") and not PROPOSAL_RE.fullmatch(args.proposal_id):
            raise DiscoveryProofsError("proposal ID must have form RP0001")
        result = args.func(args)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
