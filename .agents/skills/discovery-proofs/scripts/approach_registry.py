#!/usr/bin/env python3
"""Create, allocate, block, reopen, and inspect mathematical approach families."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from _common import (
    DiscoveryProofsError,
    FAMILY_ID_RE,
    find_by_id,
    load_problem_state,
    next_registry_id,
    read_json,
    relative_posix,
    round_number,
    utc_now,
    write_json,
)

ACTIVE_STATUSES = {"active", "promising", "solved"}
BLOCKED_STATUSES = {"blocked", "blocked_equivalent_strength"}
ALL_STATUSES = {
    "active",
    "promising",
    "blocked",
    "blocked_equivalent_strength",
    "refuted",
    "retired",
    "merged",
    "solved",
}


def registry_path(problem_dir: Path) -> Path:
    return problem_dir / "portfolio" / "approach_registry.json"


def load_registry(problem_dir: Path) -> dict[str, Any]:
    return read_json(registry_path(problem_dir), expected_type=dict)


def save_registry(problem_dir: Path, registry: dict[str, Any]) -> None:
    registry["updated_at"] = utc_now()
    write_json(registry_path(problem_dir), registry)


def add_history(registry: dict[str, Any], action: str, **details: Any) -> None:
    registry.setdefault("history", []).append({"at": utc_now(), "action": action, **details})


def normalize_mechanism(text: str) -> str:
    return " ".join(text.lower().split())


def cmd_new(args: argparse.Namespace) -> dict[str, Any]:
    problem_dir = args.problem_dir.resolve()
    load_problem_state(problem_dir)
    registry = load_registry(problem_dir)
    families = registry.setdefault("families", [])
    mechanism = normalize_mechanism(args.core_mechanism)
    exact_duplicates = [
        family for family in families if normalize_mechanism(str(family.get("core_mechanism", ""))) == mechanism
    ]
    if exact_duplicates:
        ids = ", ".join(str(f["family_id"]) for f in exact_duplicates)
        raise DiscoveryProofsError(
            f"core mechanism duplicates existing family/families {ids}; refine the mechanism or use the existing family"
        )
    family_id = next_registry_id(families, "family_id", "F")
    now = utc_now()
    entry = {
        "family_id": family_id,
        "name": args.name.strip(),
        "core_mechanism": args.core_mechanism.strip(),
        "distinguishing_feature": args.distinguishing_feature.strip(),
        "status": args.status,
        "maturity": "seed",
        "created_round": args.round,
        "created_at": now,
        "statement_ids": [],
        "incompatible_with": sorted(set(args.incompatible_with or [])),
        "allocations": [],
        "evidence_for": [],
        "evidence_against": [],
        "blocker": None,
        "new_mechanism_required": False,
        "reopen_history": [],
        "history": [{"at": now, "action": "created", "round": args.round}],
    }
    families.append(entry)
    add_history(registry, "family_created", family_id=family_id, round=args.round)
    save_registry(problem_dir, registry)
    return entry


def resolve_round_dir(problem_dir: Path, value: Path | None, number: int | None) -> Path:
    if value is not None:
        round_dir = value.resolve()
        if round_dir.parent.parent != problem_dir:
            raise DiscoveryProofsError("--round-dir does not belong to --problem-dir")
        round_number(round_dir)
        return round_dir
    if number is None:
        state = load_problem_state(problem_dir)
        number = int(state["current_round"])
    if number < 1:
        raise DiscoveryProofsError("no active round; create one with start_round.py")
    round_dir = problem_dir / "rounds" / f"round-{number:03d}"
    if not round_dir.is_dir():
        raise DiscoveryProofsError(f"round directory does not exist: {round_dir}")
    return round_dir


def cmd_allocate(args: argparse.Namespace) -> dict[str, Any]:
    problem_dir = args.problem_dir.resolve()
    registry = load_registry(problem_dir)
    family = find_by_id(registry.get("families", []), "family_id", args.family_id)
    if family.get("status") in BLOCKED_STATUSES or family.get("new_mechanism_required"):
        raise DiscoveryProofsError(
            f"family {args.family_id} is blocked; reopen it with a materially new mechanism before allocation"
        )
    if family.get("status") not in ACTIVE_STATUSES:
        raise DiscoveryProofsError(
            f"family {args.family_id} has non-allocatable status {family.get('status')}"
        )
    round_dir = resolve_round_dir(problem_dir, args.round_dir, args.round)
    number = round_number(round_dir)
    manifest_path = round_dir / "round_manifest.json"
    manifest = read_json(manifest_path, expected_type=dict)
    if args.phase == "discovery":
        if args.family_id != manifest.get("primary_family_id"):
            raise DiscoveryProofsError(
                "one round owns one primary mechanism; discovery variants must stay in its primary family"
            )
        variant_ids = {
            item.get("variant_id") for item in manifest.get("internal_variants", []) if isinstance(item, dict)
        }
        if not args.variant_id or args.variant_id not in variant_ids:
            raise DiscoveryProofsError(
                f"discovery allocation requires a registered internal variant ID: {sorted(variant_ids)}"
            )
    path = Path(args.assignment_path)
    if path.is_absolute():
        try:
            assignment_path = relative_posix(path, problem_dir)
        except ValueError as exc:
            raise DiscoveryProofsError("absolute assignment path must be inside the problem workspace") from exc
    else:
        assignment_path = path.as_posix()
    existing = [
        item
        for fam in registry.get("families", [])
        for item in fam.get("allocations", [])
        if item.get("round") == number and item.get("agent") == args.agent
    ]
    if existing and not args.allow_same_agent_multiple:
        raise DiscoveryProofsError(
            f"agent {args.agent} already has a round-{number:03d} allocation; preserve independence or pass --allow-same-agent-multiple with a reason"
        )
    allocation = {
        "allocation_id": f"A{number:03d}-{sum(len(f.get('allocations', [])) for f in registry.get('families', [])) + 1:04d}",
        "round": number,
        "family_id": args.family_id,
        "variant_id": args.variant_id,
        "agent": args.agent,
        "role": args.role,
        "phase": args.phase,
        "assignment_path": assignment_path,
        "mechanism_note": args.mechanism_note,
        "blind_to_other_current_round_teams": not args.cross_pollination,
        "cross_pollination": args.cross_pollination,
        "created_at": utc_now(),
    }
    family.setdefault("allocations", []).append(allocation)
    family.setdefault("history", []).append(
        {"at": utc_now(), "action": "allocated", "round": number, "allocation_id": allocation["allocation_id"]}
    )
    add_history(
        registry,
        "family_allocated",
        family_id=args.family_id,
        round=number,
        allocation_id=allocation["allocation_id"],
    )
    save_registry(problem_dir, registry)

    manifest.setdefault("allocations", []).append(allocation)
    manifest["updated_at"] = utc_now()
    write_json(manifest_path, manifest)
    return allocation


def cmd_block(args: argparse.Namespace) -> dict[str, Any]:
    problem_dir = args.problem_dir.resolve()
    registry = load_registry(problem_dir)
    family = find_by_id(registry.get("families", []), "family_id", args.family_id)
    if not args.blocking_lemma.strip() or not args.reason.strip():
        raise DiscoveryProofsError("blocking lemma and reason must be concrete and nonempty")
    status = "blocked_equivalent_strength" if args.strength_relation == "equivalent" else "blocked"
    blocker = {
        "statement_id": args.blocker_statement_id,
        "blocking_lemma": args.blocking_lemma.strip(),
        "strength_relation_to_target": args.strength_relation,
        "reason": args.reason.strip(),
        "round": args.round,
        "blocked_at": utc_now(),
    }
    family["status"] = status
    family["blocker"] = blocker
    family["new_mechanism_required"] = True
    family.setdefault("history", []).append(
        {"at": utc_now(), "action": "blocked", "status": status, "blocker": blocker}
    )
    add_history(registry, "family_blocked", family_id=args.family_id, status=status, round=args.round)
    save_registry(problem_dir, registry)
    return family


def cmd_reopen(args: argparse.Namespace) -> dict[str, Any]:
    problem_dir = args.problem_dir.resolve()
    registry = load_registry(problem_dir)
    family = find_by_id(registry.get("families", []), "family_id", args.family_id)
    if family.get("status") not in BLOCKED_STATUSES or not family.get("new_mechanism_required"):
        raise DiscoveryProofsError(f"family {args.family_id} is not blocked pending a new mechanism")
    endorsers = list(dict.fromkeys(args.endorsed_by))
    if len(endorsers) < 2:
        raise DiscoveryProofsError("reopening requires at least two independent endorsers")
    normalized = normalize_mechanism(args.new_mechanism)
    if len(normalized) < 20:
        raise DiscoveryProofsError("--new-mechanism must describe a material mathematical mechanism")
    old_core = normalize_mechanism(str(family.get("core_mechanism", "")))
    if normalized == old_core:
        raise DiscoveryProofsError("the proposed mechanism is identical to the blocked core mechanism")
    record = {
        "round": args.round,
        "new_mechanism": args.new_mechanism.strip(),
        "endorsed_by": endorsers,
        "evidence": args.evidence,
        "prior_blocker": family.get("blocker"),
        "reopened_at": utc_now(),
    }
    family.setdefault("reopen_history", []).append(record)
    family["status"] = "active"
    family["maturity"] = "reopened"
    family["new_mechanism_required"] = False
    family["blocker"] = None
    family.setdefault("history", []).append({"at": utc_now(), "action": "reopened", **record})
    add_history(registry, "family_reopened", family_id=args.family_id, round=args.round)
    save_registry(problem_dir, registry)
    return family


def cmd_set_status(args: argparse.Namespace) -> dict[str, Any]:
    problem_dir = args.problem_dir.resolve()
    registry = load_registry(problem_dir)
    family = find_by_id(registry.get("families", []), "family_id", args.family_id)
    if args.status in BLOCKED_STATUSES:
        raise DiscoveryProofsError("use the block subcommand so the exact blocker is recorded")
    if family.get("status") in BLOCKED_STATUSES and args.status in ACTIVE_STATUSES:
        raise DiscoveryProofsError("use the reopen subcommand with a new mechanism and endorsements")
    old = family.get("status")
    family["status"] = args.status
    family.setdefault("history", []).append(
        {"at": utc_now(), "action": "status_changed", "from": old, "to": args.status, "reason": args.reason, "round": args.round}
    )
    add_history(registry, "family_status_changed", family_id=args.family_id, old=old, new=args.status)
    save_registry(problem_dir, registry)
    return family


def cmd_summary(args: argparse.Namespace) -> dict[str, Any]:
    problem_dir = args.problem_dir.resolve()
    registry = load_registry(problem_dir)
    families = registry.get("families", [])
    round_filter = args.round
    allocation_counts: Counter[str] = Counter()
    for family in families:
        for allocation in family.get("allocations", []):
            if round_filter is None or allocation.get("round") == round_filter:
                allocation_counts[family["family_id"]] += 1
    total = sum(allocation_counts.values())
    return {
        "family_count": len(families),
        "status_counts": dict(Counter(f.get("status") for f in families)),
        "round": round_filter,
        "allocations": {
            family_id: {
                "count": count,
                "share": count / total if total else 0.0,
            }
            for family_id, count in sorted(allocation_counts.items())
        },
        "blocked": [
            {
                "family_id": f["family_id"],
                "status": f.get("status"),
                "blocker": f.get("blocker"),
            }
            for f in families
            if f.get("status") in BLOCKED_STATUSES
        ],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    new = subparsers.add_parser("new", help="register a genuinely distinct approach family")
    new.add_argument("--problem-dir", type=Path, required=True)
    new.add_argument("--name", required=True)
    new.add_argument("--core-mechanism", required=True)
    new.add_argument("--distinguishing-feature", required=True)
    new.add_argument("--status", choices=sorted(ACTIVE_STATUSES), default="active")
    new.add_argument("--round", type=int, default=0)
    new.add_argument("--incompatible-with", nargs="*", default=[])
    new.set_defaults(func=cmd_new)

    allocate = subparsers.add_parser("allocate", help="assign an agent to one family and round")
    allocate.add_argument("--problem-dir", type=Path, required=True)
    allocate.add_argument("--family-id", required=True)
    allocate.add_argument("--variant-id")
    allocate.add_argument("--round-dir", type=Path)
    allocate.add_argument("--round", type=int)
    allocate.add_argument("--agent", required=True)
    allocate.add_argument("--role", required=True)
    allocate.add_argument(
        "--phase",
        choices=("discovery", "conjecture", "proof", "critique", "synthesis", "literature", "formal", "compute"),
        default="discovery",
    )
    allocate.add_argument("--assignment-path", required=True)
    allocate.add_argument("--mechanism-note", required=True)
    allocate.add_argument("--cross-pollination", action="store_true")
    allocate.add_argument("--allow-same-agent-multiple", action="store_true")
    allocate.set_defaults(func=cmd_allocate)

    block = subparsers.add_parser("block", help="block a stalled family at an exact missing lemma")
    block.add_argument("--problem-dir", type=Path, required=True)
    block.add_argument("--family-id", required=True)
    block.add_argument("--round", type=int, required=True)
    block.add_argument("--blocker-statement-id")
    block.add_argument("--blocking-lemma", required=True)
    block.add_argument("--strength-relation", choices=("weaker", "equivalent", "stronger", "unknown"), required=True)
    block.add_argument("--reason", required=True)
    block.set_defaults(func=cmd_block)

    reopen = subparsers.add_parser("reopen", help="reopen a blocked family only with a new mechanism")
    reopen.add_argument("--problem-dir", type=Path, required=True)
    reopen.add_argument("--family-id", required=True)
    reopen.add_argument("--round", type=int, default=0)
    reopen.add_argument("--new-mechanism", required=True)
    reopen.add_argument("--endorsed-by", nargs="+", required=True)
    reopen.add_argument("--evidence", default="")
    reopen.set_defaults(func=cmd_reopen)

    status = subparsers.add_parser("set-status", help="set a non-blocking family status")
    status.add_argument("--problem-dir", type=Path, required=True)
    status.add_argument("--family-id", required=True)
    status.add_argument("--status", choices=sorted(ALL_STATUSES - BLOCKED_STATUSES), required=True)
    status.add_argument("--reason", required=True)
    status.add_argument("--round", type=int, default=0)
    status.set_defaults(func=cmd_set_status)

    summary = subparsers.add_parser("summary", help="summarize portfolio concentration and blockers")
    summary.add_argument("--problem-dir", type=Path, required=True)
    summary.add_argument("--round", type=int)
    summary.set_defaults(func=cmd_summary)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if hasattr(args, "family_id") and not FAMILY_ID_RE.fullmatch(args.family_id):
            raise DiscoveryProofsError("family ID must have form F0001")
        result = args.func(args)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
