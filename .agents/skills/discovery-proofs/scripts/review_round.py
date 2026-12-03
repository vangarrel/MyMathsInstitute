#!/usr/bin/env python3
"""Record an event-triggered mathematical milestone review for an active round."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from _common import DiscoveryProofsError, problem_dir_from_round, read_json, relative_posix, sha256_file, utc_now, write_json

DECISIONS = {"continue", "expand", "close"}
RESOURCE_ACTIONS = {"maintain", "increase", "decrease", "terminate"}
MILESTONE_STATUSES = {"achieved", "partial", "failed", "blocked"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--round-dir", type=Path, required=True)
    parser.add_argument("--review-file", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        round_dir = args.round_dir.resolve()
        problem_dir = problem_dir_from_round(round_dir)
        manifest_path = round_dir / "round_manifest.json"
        manifest = read_json(manifest_path, expected_type=dict)
        if manifest.get("status") in {"closed", "successful"}:
            raise DiscoveryProofsError("cannot review a closed round")
        source = args.review_file.resolve()
        try:
            source_rel = relative_posix(source, problem_dir)
        except ValueError as exc:
            raise DiscoveryProofsError("milestone review must be archived inside the problem workspace") from exc
        review = read_json(source, expected_type=dict)
        if review.get("proposal_id") != manifest.get("proposal_id") or int(review.get("round", -1)) != int(manifest.get("round", -2)):
            raise DiscoveryProofsError("milestone review is not bound to this round proposal")
        if review.get("decision") not in DECISIONS:
            raise DiscoveryProofsError(f"invalid milestone decision: {review.get('decision')}")
        if review.get("resource_action") not in RESOURCE_ACTIONS:
            raise DiscoveryProofsError("milestone review lacks a valid resource_action")
        if review.get("decision") == "close" and review.get("resource_action") != "terminate":
            raise DiscoveryProofsError("a closure review must terminate the round resource envelope")
        if review.get("decision") != "close" and review.get("resource_action") == "terminate":
            raise DiscoveryProofsError("a continuing round may not terminate its resources")
        if review.get("decision") != "close" and len(str(review.get("next_checkpoint_trigger", "")).strip()) < 12:
            raise DiscoveryProofsError("continuing reviews require a mathematical event for the next checkpoint")
        milestones = review.get("milestone_assessments", [])
        if not milestones:
            raise DiscoveryProofsError("milestone review must assess at least one declared mathematical milestone")
        declared = set(manifest.get("mathematical_milestones", []))
        for item in milestones:
            if item.get("milestone") not in declared:
                raise DiscoveryProofsError(f"review assesses undeclared milestone: {item.get('milestone')}")
            if item.get("status") not in MILESTONE_STATUSES or len(str(item.get("evidence", "")).strip()) < 12:
                raise DiscoveryProofsError("each milestone needs a valid status and concrete evidence")
        if len(str(review.get("kill_criteria_evaluation", "")).strip()) < 20:
            raise DiscoveryProofsError("review lacks a concrete kill-criteria evaluation")
        reviewers = list(dict.fromkeys(review.get("reviewed_by", [])))
        if len(reviewers) < 2:
            raise DiscoveryProofsError("milestone review requires two distinct reviewers")
        if (manifest.get("orchestrator") or {}).get("name") not in reviewers:
            raise DiscoveryProofsError("round orchestrator must participate in milestone review")
        record = {
            "path": source_rel,
            "sha256": sha256_file(source),
            "decision": review["decision"],
            "resource_action": review["resource_action"],
            "next_checkpoint_trigger": review.get("next_checkpoint_trigger"),
            "reviewed_by": reviewers,
            "reviewed_at": utc_now(),
        }
        manifest.setdefault("milestone_reviews", []).append(record)
        manifest["resource_status"] = review["resource_action"]
        manifest["next_checkpoint_trigger"] = review.get("next_checkpoint_trigger")
        manifest["updated_at"] = utc_now()
        write_json(manifest_path, manifest)
        print(json.dumps(record, indent=2, ensure_ascii=False))
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
