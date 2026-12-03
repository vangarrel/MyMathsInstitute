#!/usr/bin/env python3
"""Register, transition, and inspect precise mathematical statements."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from _common import (
    DiscoveryProofsError,
    SHA256_RE,
    STATEMENT_ID_RE,
    find_by_id,
    load_problem_state,
    next_registry_id,
    normalize_relation,
    read_json,
    relative_posix,
    sha256_text,
    utc_now,
    write_json,
)

STATEMENT_TYPES = {
    "target",
    "intermediate",
    "equivalence",
    "reduction",
    "adjacent",
    "obstruction",
    "counterexample",
    "classification",
}
STATUSES = {
    "candidate",
    "plausible",
    "selected_for_proof",
    "proof_in_progress",
    "verified",
    "conditional",
    "refuted",
    "blocked",
    "superseded",
    "retired",
}
TRANSITIONS = {
    "candidate": {"plausible", "selected_for_proof", "refuted", "blocked", "superseded", "retired"},
    "plausible": {"selected_for_proof", "refuted", "blocked", "superseded", "retired"},
    "selected_for_proof": {"proof_in_progress", "refuted", "blocked", "superseded", "retired"},
    "proof_in_progress": {"verified", "conditional", "refuted", "blocked", "superseded", "retired"},
    "verified": {"superseded"},
    "conditional": {"verified", "superseded"},
    "refuted": {"superseded"},
    "blocked": {"selected_for_proof", "superseded", "retired"},
    "superseded": set(),
    "retired": {"selected_for_proof"},
}


def statement_path(problem_dir: Path) -> Path:
    return problem_dir / "portfolio" / "statement_registry.json"


def load_registry(problem_dir: Path) -> dict[str, Any]:
    return read_json(statement_path(problem_dir), expected_type=dict)


def save_registry(problem_dir: Path, registry: dict[str, Any]) -> None:
    registry["updated_at"] = utc_now()
    write_json(statement_path(problem_dir), registry)


def update_dependency_graph(problem_dir: Path, entry: dict[str, Any]) -> None:
    path = problem_dir / "portfolio" / "dependency_graph.json"
    graph = read_json(path, expected_type=dict)
    nodes = graph.setdefault("nodes", [])
    existing = next((node for node in nodes if node.get("statement_id") == entry["statement_id"]), None)
    node_data = {
        "statement_id": entry["statement_id"],
        "title": entry["title"],
        "type": entry["type"],
        "status": entry["status"],
        "relation_to_target": entry["relation_to_target"],
    }
    if existing is None:
        nodes.append(node_data)
    else:
        existing.update(node_data)
    edges = [edge for edge in graph.setdefault("edges", []) if edge.get("to") != entry["statement_id"] or edge.get("kind") != "depends_on"]
    for dependency in entry.get("dependency_ids", []):
        edges.append({"from": dependency, "to": entry["statement_id"], "kind": "depends_on"})
    graph["edges"] = edges
    graph["updated_at"] = utc_now()
    write_json(path, graph)


def read_statement_text(args: argparse.Namespace) -> str:
    if args.statement_file:
        source = args.statement_file.resolve()
        if not source.is_file():
            raise DiscoveryProofsError(f"statement file does not exist: {source}")
        text = source.read_text(encoding="utf-8").strip()
    else:
        text = args.statement_text.strip()
    if not text:
        raise DiscoveryProofsError("exact statement may not be empty")
    if len(text) < 8:
        raise DiscoveryProofsError("exact statement is too short to be safely identified")
    return text


def cmd_new(args: argparse.Namespace) -> dict[str, Any]:
    problem_dir = args.problem_dir.resolve()
    load_problem_state(problem_dir)
    registry = load_registry(problem_dir)
    approach = read_json(problem_dir / "portfolio" / "approach_registry.json", expected_type=dict)
    family_ids = list(dict.fromkeys(args.family_id))
    known_families = {f.get("family_id") for f in approach.get("families", [])}
    unknown = sorted(set(family_ids) - known_families)
    if unknown:
        raise DiscoveryProofsError(f"unknown approach-family IDs: {unknown}")
    dependencies = list(dict.fromkeys(args.depends_on or []))
    known_statements = {s.get("statement_id") for s in registry.get("statements", [])}
    unknown_dependencies = sorted(set(dependencies) - known_statements)
    if unknown_dependencies:
        raise DiscoveryProofsError(f"unknown dependency statement IDs: {unknown_dependencies}")
    exact_statement = read_statement_text(args)
    duplicate = [
        s for s in registry.get("statements", []) if s.get("exact_statement_sha256") == sha256_text(exact_statement)
    ]
    if duplicate:
        raise DiscoveryProofsError(
            f"identical exact statement already registered as {duplicate[0]['statement_id']}"
        )
    statement_id = next_registry_id(registry.setdefault("statements", []), "statement_id", "S")
    now = utc_now()
    entry = {
        "statement_id": statement_id,
        "title": args.title.strip(),
        "type": args.type,
        "exact_statement_tex": exact_statement,
        "exact_statement_sha256": sha256_text(exact_statement),
        "assumptions": args.assumption or [],
        "ambient_category": args.ambient_category,
        "family_ids": family_ids,
        "relation_to_target": normalize_relation(args.relation_to_target),
        "progress_link": args.progress_link,
        "dependency_ids": dependencies,
        "acceptance_test": args.acceptance_test.strip(),
        "disproof_tests": args.disproof_test or [],
        "source_refs": args.source_ref or [],
        "status": "candidate",
        "proof_artifacts": [],
        "critic_artifacts": [],
        "canonical_hash": None,
        "created_round": args.round,
        "created_at": now,
        "history": [{"at": now, "action": "created", "round": args.round}],
    }
    registry["statements"].append(entry)
    registry.setdefault("history", []).append(
        {"at": now, "action": "statement_created", "statement_id": statement_id, "round": args.round}
    )
    save_registry(problem_dir, registry)
    for family in approach.get("families", []):
        if family.get("family_id") in family_ids and statement_id not in family.setdefault("statement_ids", []):
            family["statement_ids"].append(statement_id)
    approach["updated_at"] = now
    write_json(problem_dir / "portfolio" / "approach_registry.json", approach)
    update_dependency_graph(problem_dir, entry)
    return entry


def artifact_path(problem_dir: Path, value: str | None) -> str | None:
    if not value:
        return None
    path = Path(value)
    if not path.is_absolute():
        path = problem_dir / path
    path = path.resolve()
    if not path.is_file():
        raise DiscoveryProofsError(f"artifact does not exist: {path}")
    try:
        return relative_posix(path, problem_dir)
    except ValueError as exc:
        raise DiscoveryProofsError("artifact must be inside the problem workspace") from exc


def cmd_set_status(args: argparse.Namespace) -> dict[str, Any]:
    problem_dir = args.problem_dir.resolve()
    registry = load_registry(problem_dir)
    entry = find_by_id(registry.get("statements", []), "statement_id", args.statement_id)
    old = entry.get("status")
    if args.status == old:
        return entry
    if not args.force and args.status not in TRANSITIONS.get(str(old), set()):
        raise DiscoveryProofsError(f"invalid statement transition {old} -> {args.status}")
    proof = artifact_path(problem_dir, args.proof_artifact)
    critic = artifact_path(problem_dir, args.critic_artifact)
    if args.status in {"verified", "conditional"}:
        if not args.canonical_hash or not SHA256_RE.fullmatch(args.canonical_hash):
            raise DiscoveryProofsError("verified or conditional status requires --canonical-hash")
        proof = proof or (entry.get("proof_artifacts")[-1] if entry.get("proof_artifacts") else None)
        critic = critic or (entry.get("critic_artifacts")[-1] if entry.get("critic_artifacts") else None)
        if not proof or not critic:
            raise DiscoveryProofsError(
                "verified or conditional status requires proof and critic artifact paths"
            )
        entry["canonical_hash"] = args.canonical_hash
    if proof and proof not in entry.setdefault("proof_artifacts", []):
        entry["proof_artifacts"].append(proof)
    if critic and critic not in entry.setdefault("critic_artifacts", []):
        entry["critic_artifacts"].append(critic)
    entry["status"] = args.status
    event = {
        "at": utc_now(),
        "action": "status_changed",
        "from": old,
        "to": args.status,
        "reason": args.reason,
        "round": args.round,
        "canonical_hash": args.canonical_hash,
    }
    entry.setdefault("history", []).append(event)
    registry.setdefault("history", []).append(
        {"at": event["at"], "action": "statement_status_changed", "statement_id": args.statement_id, "from": old, "to": args.status}
    )
    save_registry(problem_dir, registry)
    update_dependency_graph(problem_dir, entry)
    return entry


def cmd_attach(args: argparse.Namespace) -> dict[str, Any]:
    problem_dir = args.problem_dir.resolve()
    registry = load_registry(problem_dir)
    entry = find_by_id(registry.get("statements", []), "statement_id", args.statement_id)
    proof = artifact_path(problem_dir, args.proof_artifact)
    critic = artifact_path(problem_dir, args.critic_artifact)
    if proof and proof not in entry.setdefault("proof_artifacts", []):
        entry["proof_artifacts"].append(proof)
    if critic and critic not in entry.setdefault("critic_artifacts", []):
        entry["critic_artifacts"].append(critic)
    if args.canonical_hash:
        if not SHA256_RE.fullmatch(args.canonical_hash):
            raise DiscoveryProofsError("invalid SHA-256")
        entry["canonical_hash"] = args.canonical_hash
    entry.setdefault("history", []).append(
        {"at": utc_now(), "action": "artifacts_attached", "proof": proof, "critic": critic, "canonical_hash": args.canonical_hash}
    )
    save_registry(problem_dir, registry)
    return entry


def cmd_show(args: argparse.Namespace) -> dict[str, Any]:
    registry = load_registry(args.problem_dir.resolve())
    if args.statement_id:
        return find_by_id(registry.get("statements", []), "statement_id", args.statement_id)
    return {
        "count": len(registry.get("statements", [])),
        "statements": [
            {
                "statement_id": entry.get("statement_id"),
                "title": entry.get("title"),
                "type": entry.get("type"),
                "status": entry.get("status"),
                "relation_to_target": entry.get("relation_to_target"),
                "family_ids": entry.get("family_ids"),
            }
            for entry in registry.get("statements", [])
        ],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    new = subparsers.add_parser("new", help="register an exact candidate statement")
    new.add_argument("--problem-dir", type=Path, required=True)
    new.add_argument("--title", required=True)
    new.add_argument("--type", choices=sorted(STATEMENT_TYPES), required=True)
    source = new.add_mutually_exclusive_group(required=True)
    source.add_argument("--statement-file", type=Path)
    source.add_argument("--statement-text")
    new.add_argument("--family-id", nargs="+", required=True)
    new.add_argument("--relation-to-target", required=True)
    new.add_argument("--acceptance-test", required=True)
    new.add_argument("--assumption", action="append")
    new.add_argument("--ambient-category", default="")
    new.add_argument("--progress-link", default="")
    new.add_argument("--depends-on", action="append")
    new.add_argument("--disproof-test", action="append")
    new.add_argument("--source-ref", action="append")
    new.add_argument("--round", type=int, default=0)
    new.set_defaults(func=cmd_new)

    status = subparsers.add_parser("set-status", help="make an evidence-state transition")
    status.add_argument("--problem-dir", type=Path, required=True)
    status.add_argument("--statement-id", required=True)
    status.add_argument("--status", choices=sorted(STATUSES), required=True)
    status.add_argument("--reason", required=True)
    status.add_argument("--round", type=int, default=0)
    status.add_argument("--canonical-hash")
    status.add_argument("--proof-artifact")
    status.add_argument("--critic-artifact")
    status.add_argument("--force", action="store_true")
    status.set_defaults(func=cmd_set_status)

    attach = subparsers.add_parser("attach", help="attach proof, critic, or canonical hash")
    attach.add_argument("--problem-dir", type=Path, required=True)
    attach.add_argument("--statement-id", required=True)
    attach.add_argument("--proof-artifact")
    attach.add_argument("--critic-artifact")
    attach.add_argument("--canonical-hash")
    attach.set_defaults(func=cmd_attach)

    show = subparsers.add_parser("show", help="show one statement or registry summary")
    show.add_argument("--problem-dir", type=Path, required=True)
    show.add_argument("--statement-id")
    show.set_defaults(func=cmd_show)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if getattr(args, "statement_id", None) and not STATEMENT_ID_RE.fullmatch(args.statement_id):
            raise DiscoveryProofsError("statement ID must have form S0001")
        result = args.func(args)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
