#!/usr/bin/env python3
"""Close a non-successful discovery-proofs round after root review."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from _common import (
    DiscoveryProofsError,
    compile_tex_file,
    problem_dir_from_round,
    read_json,
    relative_posix,
    sha256_file,
    utc_now,
    write_json,
)
from round_compaction import prepare_round_compaction


STATUSES = {"irrelevant", "unproductive", "blocked", "superseded"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--round-dir", type=Path, required=True)
    parser.add_argument("--status", choices=sorted(STATUSES), required=True)
    parser.add_argument("--reason", required=True)
    parser.add_argument("--salvage-note", required=True)
    parser.add_argument("--closed-by", required=True)
    parser.add_argument("--grace-period-observed", action="store_true")
    parser.add_argument("--checkpoint-review", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if not args.grace_period_observed:
            raise DiscoveryProofsError(
                "refusing closure until the root certifies that the declared grace period was observed"
            )
        if len(args.reason.strip()) < 20:
            raise DiscoveryProofsError("closure reason must give a concrete mathematical diagnosis")
        if len(args.salvage_note.strip()) < 12:
            raise DiscoveryProofsError("salvage note must identify retained artifacts or say why none exist")

        round_dir = args.round_dir.resolve()
        problem_dir = problem_dir_from_round(round_dir)
        manifest_path = round_dir / "round_manifest.json"
        manifest = read_json(manifest_path, expected_type=dict)
        number = int(manifest.get("round"))
        if manifest.get("status") in {"successful", "closed"}:
            raise DiscoveryProofsError(f"round is already closed: {manifest.get('status')}")

        review_path = args.checkpoint_review.resolve()
        try:
            review_relative = relative_posix(review_path, problem_dir)
        except ValueError as exc:
            raise DiscoveryProofsError("checkpoint review must be archived inside the problem workspace") from exc
        review = read_json(review_path, expected_type=dict)
        if review.get("proposal_id") != manifest.get("proposal_id") or int(review.get("round", -1)) != number:
            raise DiscoveryProofsError("checkpoint review is not bound to this round proposal")
        if review.get("decision") != "close":
            raise DiscoveryProofsError("checkpoint review does not recommend closure")
        if not review.get("milestone_assessments"):
            raise DiscoveryProofsError("checkpoint review lacks mathematical milestone assessments")
        if len(str(review.get("kill_criteria_evaluation", "")).strip()) < 20:
            raise DiscoveryProofsError("checkpoint review lacks a concrete kill-criteria evaluation")
        if len(set(review.get("reviewed_by", []))) < 2:
            raise DiscoveryProofsError("round closure requires root and round-level review")
        registered = next(
            (
                item
                for item in manifest.get("milestone_reviews", [])
                if item.get("path") == review_relative and item.get("sha256") == sha256_file(review_path)
            ),
            None,
        )
        if registered is None or registered.get("decision") != "close":
            raise DiscoveryProofsError("checkpoint review must first pass review_round.py")

        synthesis_compile = None
        synthesis_path = round_dir / "05-synthesis" / "synthesis_report.tex"
        if synthesis_path.is_file():
            synthesis_compile = compile_tex_file(
                synthesis_path, output_dir=synthesis_path.parent
            )
            if synthesis_compile.get("passed") is not True:
                raise DiscoveryProofsError(
                    "an existing non-successful round synthesis must freshly compile before closure"
                )

        now = utc_now()
        manifest["status"] = "closed"
        manifest["relevance_status"] = args.status
        manifest["closure_reason"] = args.reason.strip()
        manifest["salvage_note"] = args.salvage_note.strip()
        manifest["closed_by"] = args.closed_by
        manifest["closed_at"] = now
        manifest["checkpoint_review"] = {
            "path": review_relative,
            "sha256": sha256_file(review_path),
        }
        write_json(manifest_path, manifest)

        state_path = problem_dir / "state.json"
        state = read_json(state_path, expected_type=dict)
        state["active_rounds"] = [
            value for value in state.setdefault("active_rounds", []) if int(value) != number
        ]
        closed = state.setdefault("closed_rounds", [])
        closed = [entry for entry in closed if int(entry.get("round", -1)) != number]
        closed.append(
            {
                "round": number,
                "status": args.status,
                "reason": args.reason.strip(),
                "salvage_note": args.salvage_note.strip(),
                "closed_by": args.closed_by,
                "closed_at": now,
                "checkpoint_review": manifest["checkpoint_review"],
            }
        )
        state["closed_rounds"] = sorted(closed, key=lambda entry: int(entry["round"]))
        state["status"] = (
            "solved"
            if state.get("target_solved")
            else "rounds_active"
            if state["active_rounds"]
            else "idle_with_frontier"
        )
        state["updated_at"] = now
        write_json(state_path, state)
        compaction = prepare_round_compaction(
            problem_dir, round_dir, closure_kind="non_successful"
        )
        print(
            json.dumps(
                {
                    "round": number,
                    "status": args.status,
                    "active_rounds": state["active_rounds"],
                    "closed_at": now,
                    "synthesis_compile": synthesis_compile,
                    "context_compaction": compaction,
                    "next_action": "review_checkpoint",
                    "next_interactive_action": None,
                },
                indent=2,
            )
        )
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
