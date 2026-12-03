#!/usr/bin/env python3
"""Version the mathematical goal through a deterministic original-problem alignment gate."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from _common import DiscoveryProofsError, load_problem_state, read_json, sha256_file, sha256_text, utc_now, write_json, atomic_write_text

RELATIONS = {"clarification", "equivalent_restatement", "strict_refinement", "proper_subgoal", "material_change"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem-dir", type=Path, required=True)
    parser.add_argument("--goal-file", type=Path, required=True)
    parser.add_argument("--relation", choices=sorted(RELATIONS), required=True)
    parser.add_argument("--alignment-argument", required=True)
    parser.add_argument("--bridge-statement-id", action="append", default=[])
    parser.add_argument("--root-author", required=True)
    parser.add_argument("--independent-reviewer", required=True)
    parser.add_argument("--user-confirmation-file", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        problem_dir = args.problem_dir.resolve()
        state = load_problem_state(problem_dir)
        if args.root_author == args.independent_reviewer:
            raise DiscoveryProofsError("goal alignment review must be independent of the root author")
        if len(args.alignment_argument.strip()) < 40:
            raise DiscoveryProofsError("alignment argument must explicitly compare the new goal with the original problem")
        source = args.goal_file.resolve()
        if not source.is_file():
            raise DiscoveryProofsError(f"new goal file does not exist: {source}")
        text = source.read_text(encoding="utf-8").strip() + "\n"
        if len(text) < 80:
            raise DiscoveryProofsError("new goal is too short to be a precise mathematical contract")
        history_path = problem_dir / "contract" / "goal_history.json"
        history = read_json(history_path, expected_type=dict)
        original_source = problem_dir / state["problem_source"]
        if sha256_file(original_source) != history.get("original_problem_sha256"):
            raise DiscoveryProofsError("immutable original problem source changed; refuse goal update")
        current = problem_dir / "contract" / "GOAL.md"
        current_hash = sha256_file(current)
        current_version = int(history.get("current_version", 0))
        current_entry = next((item for item in history.get("versions", []) if int(item.get("version", -1)) == current_version), None)
        if not current_entry or current_entry.get("goal_sha256") != current_hash:
            raise DiscoveryProofsError("current goal is not hash-bound to its immutable history entry")
        known = {
            item.get("statement_id")
            for item in read_json(problem_dir / "portfolio" / "statement_registry.json", expected_type=dict).get("statements", [])
        }
        unknown = sorted(set(args.bridge_statement_id) - known)
        if unknown:
            raise DiscoveryProofsError(f"unknown bridge statement IDs: {unknown}")
        confirmation = None
        if args.relation == "material_change":
            if args.user_confirmation_file is None:
                raise DiscoveryProofsError("material goal changes require a user confirmation artifact")
            confirmation_path = args.user_confirmation_file.resolve()
            try:
                relative = confirmation_path.relative_to(problem_dir).as_posix()
            except ValueError as exc:
                raise DiscoveryProofsError("confirmation artifact must be archived inside the problem workspace") from exc
            if not confirmation_path.is_file() or len(confirmation_path.read_text(encoding="utf-8").strip()) < 10:
                raise DiscoveryProofsError("confirmation artifact is missing or empty")
            confirmation = {"path": relative, "sha256": sha256_file(confirmation_path)}
        version = current_version + 1
        immutable = problem_dir / "contract" / "goals" / f"goal-v{version:03d}.md"
        if immutable.exists():
            raise DiscoveryProofsError(f"immutable goal version already exists: {immutable}")
        new_hash = sha256_text(text)
        if new_hash == current_hash:
            raise DiscoveryProofsError("new goal is byte-identical to the current goal")
        atomic_write_text(immutable, text)
        atomic_write_text(current, text)
        entry = {
            "version": version,
            "status": "precise" if args.relation != "proper_subgoal" else "precise_subgoal",
            "goal_path": immutable.relative_to(problem_dir).as_posix(),
            "goal_sha256": new_hash,
            "previous_version": current_version,
            "previous_goal_sha256": current_hash,
            "relation_to_previous": args.relation,
            "relation_to_original_problem": args.relation,
            "alignment_argument": args.alignment_argument.strip(),
            "bridge_statement_ids": list(dict.fromkeys(args.bridge_statement_id)),
            "material_change": args.relation == "material_change",
            "user_confirmation": confirmation,
            "root_author": args.root_author,
            "independent_reviewer": args.independent_reviewer,
            "created_at": utc_now(),
        }
        history["current_version"] = version
        history.setdefault("versions", []).append(entry)
        history["updated_at"] = utc_now()
        write_json(history_path, history)
        print(json.dumps(entry, indent=2, ensure_ascii=False))
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
