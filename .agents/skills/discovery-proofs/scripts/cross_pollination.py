#!/usr/bin/env python3
"""Exchange and independently evaluate typed mathematical objects between teams or rounds."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from _common import DiscoveryProofsError, read_json, relative_posix, sha256_file, utc_now, write_json

PACKET_RE = re.compile(r"^CP\d{4,}$")
OBJECT_TYPES = {"lemma", "definition", "example", "counterexample", "computation", "obstruction", "proof_idea", "source_theorem", "normal_form"}


def path(problem_dir: Path) -> Path:
    return problem_dir / "portfolio" / "cross_pollination_registry.json"


def cmd_create(args: argparse.Namespace) -> dict[str, Any]:
    problem_dir = args.problem_dir.resolve()
    artifact = args.artifact.resolve()
    try:
        artifact_rel = relative_posix(artifact, problem_dir)
    except ValueError as exc:
        raise DiscoveryProofsError("cross-pollination artifact must be archived in the problem workspace") from exc
    if not artifact.is_file():
        raise DiscoveryProofsError("cross-pollination artifact does not exist")
    for value, label in ((args.assumptions, "assumptions"), (args.claimed_change, "claimed change"), (args.falsification_test, "falsification test")):
        if len(value.strip()) < 12:
            raise DiscoveryProofsError(f"packet {label} is too vague")
    registry = read_json(path(problem_dir), expected_type=dict)
    packets = registry.setdefault("packets", [])
    number = max([int(str(item.get("packet_id", "CP0000"))[2:]) for item in packets] or [0]) + 1
    packet = {
        "packet_id": f"CP{number:04d}",
        "source_round": args.source_round,
        "source_team": args.source_team,
        "source_agent": args.source_agent,
        "target_round": args.target_round,
        "target_team": args.target_team,
        "object_type": args.object_type,
        "artifact_path": artifact_rel,
        "artifact_sha256": sha256_file(artifact),
        "exact_assumptions": args.assumptions.strip(),
        "evidence_status": args.evidence_status,
        "claimed_change": args.claimed_change.strip(),
        "falsification_test": args.falsification_test.strip(),
        "status": "pending_evaluation",
        "evaluation": None,
        "created_at": utc_now(),
    }
    packets.append(packet)
    registry.setdefault("history", []).append({"at": utc_now(), "action": "packet_created", "packet_id": packet["packet_id"]})
    registry["updated_at"] = utc_now()
    write_json(path(problem_dir), registry)
    return packet


def cmd_evaluate(args: argparse.Namespace) -> dict[str, Any]:
    problem_dir = args.problem_dir.resolve()
    registry = read_json(path(problem_dir), expected_type=dict)
    packet = next((item for item in registry.get("packets", []) if item.get("packet_id") == args.packet_id), None)
    if packet is None:
        raise DiscoveryProofsError(f"unknown packet ID: {args.packet_id}")
    if packet.get("status") != "pending_evaluation":
        raise DiscoveryProofsError("packet has already been evaluated")
    if args.reviewer == packet.get("source_agent"):
        raise DiscoveryProofsError("packet evaluation must be independent of its source agent")
    if len(args.test_performed.strip()) < 12 or len(args.reason.strip()) < 20:
        raise DiscoveryProofsError("packet evaluation needs a concrete test and mathematical reason")
    artifact = problem_dir / packet["artifact_path"]
    if not artifact.is_file() or sha256_file(artifact) != packet.get("artifact_sha256"):
        raise DiscoveryProofsError("packet artifact is missing or changed")
    packet["evaluation"] = {
        "verdict": args.verdict,
        "reviewer": args.reviewer,
        "test_performed": args.test_performed.strip(),
        "reason": args.reason.strip(),
        "evaluated_at": utc_now(),
    }
    packet["status"] = "evaluated"
    registry.setdefault("history", []).append({"at": utc_now(), "action": "packet_evaluated", "packet_id": args.packet_id, "verdict": args.verdict})
    registry["updated_at"] = utc_now()
    write_json(path(problem_dir), registry)
    return packet


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    sub = root.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create")
    create.add_argument("--problem-dir", type=Path, required=True)
    create.add_argument("--source-round", type=int, required=True)
    create.add_argument("--source-team", required=True)
    create.add_argument("--source-agent", required=True)
    create.add_argument("--target-round", type=int, required=True)
    create.add_argument("--target-team", required=True)
    create.add_argument("--object-type", choices=sorted(OBJECT_TYPES), required=True)
    create.add_argument("--artifact", type=Path, required=True)
    create.add_argument("--assumptions", required=True)
    create.add_argument("--evidence-status", choices=("proved", "cited", "computed", "conjectural", "refuted"), required=True)
    create.add_argument("--claimed-change", required=True)
    create.add_argument("--falsification-test", required=True)
    create.set_defaults(func=cmd_create)
    evaluate = sub.add_parser("evaluate")
    evaluate.add_argument("--problem-dir", type=Path, required=True)
    evaluate.add_argument("--packet-id", required=True)
    evaluate.add_argument("--reviewer", required=True)
    evaluate.add_argument("--verdict", choices=("accept", "reject", "inconclusive"), required=True)
    evaluate.add_argument("--test-performed", required=True)
    evaluate.add_argument("--reason", required=True)
    evaluate.set_defaults(func=cmd_evaluate)
    return root


def main() -> int:
    args = parser().parse_args()
    try:
        if hasattr(args, "packet_id") and not PACKET_RE.fullmatch(args.packet_id):
            raise DiscoveryProofsError("packet ID must have form CP0001")
        result = args.func(args)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
