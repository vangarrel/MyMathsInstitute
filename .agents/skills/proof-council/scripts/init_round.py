#!/usr/bin/env python3
"""Create the next immutable ProofCouncil round and snapshot prior state."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"missing required file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path}: {exc}") from exc


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem-dir", type=Path, required=True)
    parser.add_argument("--round", type=int, dest="round_number")
    parser.add_argument("--author-teams", type=int, default=2)
    parser.add_argument("--critic-teams", type=int, default=2)
    return parser.parse_args()


def copy_or_template(src: Path | None, template: Path, dst: Path) -> None:
    if src is not None and src.is_file():
        shutil.copy2(src, dst)
    else:
        shutil.copy2(template, dst)


def main() -> int:
    args = parse_args()
    problem_dir = args.problem_dir.resolve()
    skill_dir = Path(__file__).resolve().parents[1]
    templates = skill_dir / "assets" / "templates"

    try:
        state = load_json(problem_dir / "state.json")
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.author_teams < 2 or args.critic_teams < 2:
        print("error: at least two author and critic teams are required", file=sys.stderr)
        return 2

    next_round = args.round_number or int(state.get("current_round", 0)) + 1
    if next_round < 1:
        print("error: round number must be positive", file=sys.stderr)
        return 2
    if next_round > int(state.get("max_rounds", next_round)):
        print("error: requested round exceeds state.json max_rounds", file=sys.stderr)
        return 1

    round_dir = problem_dir / "rounds" / f"round-{next_round:03d}"
    if round_dir.exists():
        print(f"error: round already exists: {round_dir}", file=sys.stderr)
        return 1

    directories = [
        "input/previous",
        "author/independent",
        "author/cross-pollination",
        "author/consensus",
        "critic/independent",
        "critic/lean",
        "critic/cross-pollination",
        "critic/consensus",
        "council/independent",
        "council/cross-pollination",
        "council/consensus",
        "compute/tasks",
        "compute/wolfram",
        "compute/code",
        "gate/build",
    ]
    for rel in directories:
        (round_dir / rel).mkdir(parents=True, exist_ok=True)
    for i in range(1, args.author_teams + 1):
        (round_dir / "author" / "independent" / f"team-{i:02d}" / "members").mkdir(parents=True)
    for i in range(1, args.critic_teams + 1):
        (round_dir / "critic" / "independent" / f"team-{i:02d}" / "members").mkdir(parents=True)

    problem_source = problem_dir / state["problem_source"]
    if not problem_source.is_file():
        print(f"error: missing problem source: {problem_source}", file=sys.stderr)
        return 1
    shutil.copy2(problem_source, round_dir / "input" / f"problem_snapshot{problem_source.suffix}")

    previous_round = next_round - 1 if next_round > 1 else None
    previous_dir = problem_dir / "rounds" / f"round-{previous_round:03d}" if previous_round else None
    previous_answer = None
    previous_notes = None
    previous_bib = None
    if previous_dir and previous_dir.is_dir():
        for name in ("answer.tex", "research_notes.tex", "references.bib"):
            src = previous_dir / name
            if src.is_file():
                shutil.copy2(src, round_dir / "input" / "previous" / name)
        previous_answer = previous_dir / "answer.tex"
        previous_notes = previous_dir / "research_notes.tex"
        previous_bib = previous_dir / "references.bib"
        previous_report = previous_dir / "critic" / "critic_report.tex"
        previous_verdict = previous_dir / "critic" / "verdict.json"
        for src in (previous_report, previous_verdict):
            if src.is_file():
                shutil.copy2(src, round_dir / "input" / "previous" / src.name)

    copy_or_template(previous_answer, templates / "answer.tex", round_dir / "answer.tex")
    copy_or_template(previous_notes, templates / "research_notes.tex", round_dir / "research_notes.tex")
    copy_or_template(previous_bib, templates / "references.bib", round_dir / "references.bib")
    shutil.copy2(templates / "critic_report.tex", round_dir / "critic" / "critic_report.tex")
    shutil.copy2(templates / "user_questions.tex", round_dir / "council" / "user_questions.tex")

    (round_dir / "input" / "briefing.md").write_text(
        "# Round briefing\n\n"
        "## Exact problem and authoritative context\n\n"
        "## Previous verified progress\n\n"
        "## Fatal and major issues to repair\n\n"
        "## User answers added since the previous round\n\n"
        "## Available tools and constraints\n\n",
        encoding="utf-8",
    )

    verdict = {
        "schema_version": 1,
        "consensus": "revise",
        "fresh_critic": "not_run",
        "fatal_issues": [],
        "major_issues": [],
        "required_repairs": [],
        "lean": {
            "attempted": False,
            "required_for_acceptance": False,
            "verified_claim_ids": [],
            "failed_claim_ids": [],
        },
        "council_questions_pending": False,
        "answer_ready": False,
    }
    (round_dir / "critic" / "verdict.json").write_text(json.dumps(verdict, indent=2) + "\n", encoding="utf-8")
    (round_dir / "critic" / "expertise.json").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "domains": [],
                "author_teams": [],
                "critic_teams": [],
                "critic_review_modes_required": ["continuity", "fresh"],
                "lean_candidates": [],
                "compute_tasks": [],
                "possible_user_questions": [],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    now = utc_now()
    manifest = {
        "schema_version": 1,
        "round": next_round,
        "status": "created",
        "created_at": now,
        "updated_at": now,
        "previous_round": previous_round,
        "phases": {
            "briefing": "pending",
            "author_independent": "pending",
            "author_cross_pollination": "pending",
            "author_consensus": "pending",
            "critic_independent": "pending",
            "council": "not_requested",
            "compute": "not_requested",
            "critic_cross_pollination": "pending",
            "critic_consensus": "pending",
            "fresh_critic": "pending",
            "gate": "pending",
        },
        "agent_tasks": [],
        "canonical_hashes": {},
        "notes": [],
    }
    (round_dir / "round_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    state["current_round"] = next_round
    state["status"] = "active"
    state["updated_at"] = now
    (problem_dir / "state.json").write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

    print(round_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
