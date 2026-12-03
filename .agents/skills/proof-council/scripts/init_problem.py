#!/usr/bin/env python3
"""Initialize a file-backed ProofCouncil problem workspace."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

PROBLEM_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("proofcouncil/problems"))
    parser.add_argument("--problem-id", required=True)
    parser.add_argument("--title", required=True)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--problem-file", type=Path)
    source.add_argument("--problem-text")
    parser.add_argument("--profile", choices=("focused", "standard", "deep"), default="standard")
    parser.add_argument("--max-rounds", type=int)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not PROBLEM_ID_RE.fullmatch(args.problem_id):
        print("error: --problem-id must use lowercase letters, digits, and single hyphens", file=sys.stderr)
        return 2

    profile_rounds = {"focused": 2, "standard": 5, "deep": 10}
    max_rounds = args.max_rounds or profile_rounds[args.profile]
    if max_rounds < 1:
        print("error: --max-rounds must be positive", file=sys.stderr)
        return 2

    problem_dir = args.root.resolve() / args.problem_id
    if problem_dir.exists() and any(problem_dir.iterdir()):
        print(f"error: refusing to overwrite non-empty workspace: {problem_dir}", file=sys.stderr)
        return 1

    (problem_dir / "context" / "sources").mkdir(parents=True, exist_ok=True)
    (problem_dir / "context" / "user_answers").mkdir(parents=True, exist_ok=True)
    (problem_dir / "rounds").mkdir(parents=True, exist_ok=True)
    (problem_dir / "best").mkdir(parents=True, exist_ok=True)
    (problem_dir / "final").mkdir(parents=True, exist_ok=True)

    if args.problem_file:
        source_path = args.problem_file.resolve()
        if not source_path.is_file():
            print(f"error: problem file does not exist: {source_path}", file=sys.stderr)
            return 1
        suffix = source_path.suffix.lower() if source_path.suffix else ".md"
        if suffix not in {".md", ".tex", ".txt"}:
            suffix = ".md"
        target = problem_dir / f"problem{suffix}"
        shutil.copy2(source_path, target)
    else:
        target = problem_dir / "problem.md"
        target.write_text(args.problem_text.rstrip() + "\n", encoding="utf-8")

    now = utc_now()
    state = {
        "schema_version": 1,
        "problem_id": args.problem_id,
        "title": args.title,
        "problem_source": target.name,
        "status": "initialized",
        "current_round": 0,
        "accepted_round": None,
        "best_round": None,
        "profile": args.profile,
        "max_rounds": max_rounds,
        "created_at": now,
        "updated_at": now,
    }
    (problem_dir / "state.json").write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    (problem_dir / "context" / "user_context.md").write_text(
        f"# User context\n\n## Title\n\n{args.title}\n\n"
        "## Authoritative definitions and notation\n\n"
        "## Permitted assumptions and sources\n\n"
        "## Requested deliverable and constraints\n\n",
        encoding="utf-8",
    )

    print(problem_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
