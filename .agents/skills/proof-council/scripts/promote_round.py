#!/usr/bin/env python3
"""Promote a validated ProofCouncil round to best/ and, if accepted, final/."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROUND_RE = re.compile(r"^round-(\d{3,})$")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--round-dir", type=Path, required=True)
    parser.add_argument(
        "--best-known",
        action="store_true",
        help="Allow promotion of a non-accepted round to best/ with an explicit best-known label.",
    )
    return parser.parse_args()


def clear_directory(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    for child in list(path.iterdir()):
        if child.is_dir() and not child.is_symlink():
            shutil.rmtree(child)
        else:
            child.unlink()


def write_snapshot(
    destination: Path,
    sources: dict[str, Path],
    *,
    status: str,
    round_number: int,
    round_dir: Path,
) -> None:
    clear_directory(destination)
    hashes: dict[str, str] = {}
    for name, source in sources.items():
        target = destination / name
        shutil.copy2(source, target)
        hashes[name] = sha256(target)

    provenance = {
        "schema_version": 1,
        "status": status,
        "round": round_number,
        "source_round": str(round_dir),
        "promoted_at": utc_now(),
        "hashes": hashes,
        "limitations": [] if status == "accepted" else [
            "This round did not pass every strict acceptance gate."
        ],
    }
    (destination / "provenance.json").write_text(
        json.dumps(provenance, indent=2) + "\n", encoding="utf-8"
    )


def main() -> int:
    args = parse_args()
    round_dir = args.round_dir.resolve()
    match = ROUND_RE.fullmatch(round_dir.name)
    if not match or round_dir.parent.name != "rounds":
        print("error: --round-dir must be .../rounds/round-NNN", file=sys.stderr)
        return 2
    round_number = int(match.group(1))
    problem_dir = round_dir.parent.parent

    gate_path = round_dir / "gate" / "gate.json"
    if not gate_path.is_file():
        print(f"error: missing gate: {gate_path}", file=sys.stderr)
        return 1
    try:
        gate = read_json(gate_path)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: invalid gate JSON: {exc}", file=sys.stderr)
        return 1

    accepted = bool(gate.get("passed")) and gate.get("mode") == "strict"
    if not accepted and not args.best_known:
        print(
            "error: round did not pass the strict gate; use --best-known only for labelled salvage",
            file=sys.stderr,
        )
        return 1

    sources = {
        "answer.tex": round_dir / "answer.tex",
        "research_notes.tex": round_dir / "research_notes.tex",
        "references.bib": round_dir / "references.bib",
        "critic_report.tex": round_dir / "critic" / "critic_report.tex",
        "verdict.json": round_dir / "critic" / "verdict.json",
        "gate.json": gate_path,
        "round_manifest.json": round_dir / "round_manifest.json",
    }
    missing = [str(path) for path in sources.values() if not path.is_file()]
    if missing:
        print(f"error: missing canonical files: {missing}", file=sys.stderr)
        return 1

    status = "accepted" if accepted else "best_known"
    best_dir = problem_dir / "best"
    write_snapshot(
        best_dir,
        sources,
        status=status,
        round_number=round_number,
        round_dir=round_dir,
    )

    final_dir: Path | None = None
    if accepted:
        final_dir = problem_dir / "final"
        write_snapshot(
            final_dir,
            sources,
            status="accepted",
            round_number=round_number,
            round_dir=round_dir,
        )

    state_path = problem_dir / "state.json"
    try:
        state = read_json(state_path)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: invalid state.json: {exc}", file=sys.stderr)
        return 1
    state["status"] = status
    state["best_round"] = round_number
    if accepted:
        state["accepted_round"] = round_number
    state["updated_at"] = utc_now()
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "status": status,
                "round": round_number,
                "best": str(best_dir),
                "final": str(final_dir) if final_dir is not None else None,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
