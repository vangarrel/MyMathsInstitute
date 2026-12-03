#!/usr/bin/env python3
"""Freeze and review round checkpoints; record real host compaction only when attested.

Legacy function names and state keys are retained for existing programmes.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

from _common import (
    DiscoveryProofsError,
    atomic_write_text,
    problem_dir_from_round,
    read_json,
    relative_posix,
    sha256_file,
    utc_now,
    write_json,
)

COMPACT_COMMAND = "/compact"
LEGACY_PREPARED_STATUS = "awaiting_interactive_compaction"
PREPARED_STATUS = "awaiting_checkpoint_review"
PREPARED_STATUSES = {PREPARED_STATUS, LEGACY_PREPARED_STATUS}
COMPLETED_STATUS = "completed"


def _artifact(
    problem_dir: Path, path: Path, *, role: str, immutable: bool = True
) -> dict[str, Any]:
    if not path.is_file():
        raise DiscoveryProofsError(f"context handoff artifact is missing: {path}")
    return {
        "role": role,
        "path": relative_posix(path, problem_dir),
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
        "immutable_until_acknowledgement": immutable,
    }


def _verify_handoff_files(problem_dir: Path, record: dict[str, Any]) -> None:
    for path_key, hash_key in (
        ("handoff_json", "handoff_json_sha256"),
        ("handoff_markdown", "handoff_markdown_sha256"),
    ):
        path = problem_dir / str(record.get(path_key, ""))
        if not path.is_file() or sha256_file(path) != record.get(hash_key):
            raise DiscoveryProofsError(
                f"end-of-round context handoff is missing or changed: {record.get(path_key)}"
            )


def _upsert_state_record(state: dict[str, Any], record: dict[str, Any]) -> None:
    number = int(record["round"])
    records = [
        item
        for item in state.setdefault("context_compactions", [])
        if int(item.get("round", -1)) != number
    ]
    records.append(record)
    state["context_compactions"] = sorted(
        records, key=lambda item: int(item["round"])
    )


def _render_handoff(payload: dict[str, Any]) -> str:
    lines = [
        f"# Round {int(payload['round']):03d} context handoff",
        "",
        f"- Closure kind: `{payload['closure_kind']}`",
        f"- Mathematical outcome: {payload['mathematical_outcome']}",
        f"- Current goal: `{payload['goal']['path']}` (`{payload['goal']['sha256']}`)",
        f"- Other active rounds at handoff: `{payload['active_rounds']}`",
        "- Required next action: reread and verify the checkpoint",
        "- Host compaction: optional, through a supported operation only",
        "",
        "## Durable artifacts",
        "",
        "| Role | Path | SHA-256 |",
        "|---|---|---|",
    ]
    for item in payload["artifacts"]:
        lines.append(f"| {item['role']} | `{item['path']}` | `{item['sha256']}` |")
    lines.extend(
        [
            "",
            "## Required transition",
            "",
            "Reread this handoff and the current goal, reconcile live state with the frozen "
            "snapshot, then run `round_compaction.py acknowledge --checkpoint-reviewed` "
            "with the round and configured root arguments before another round or programme synthesis. "
            "This review can happen in the current context; no host compaction is required.",
            "",
            "After an actual context transition, verify and reread the checkpoint again. "
            "Use `--interactive-command-confirmed` only to attest an actual supported host "
            "compaction event, never as a substitute for an unavailable operation.",
            "",
            "Compilation, proof coverage, and mathematical acceptance remain governed by "
            "their hash-bound artifacts; context compaction changes no evidence state.",
            "",
        ]
    )
    return "\n".join(lines)


def prepare_round_compaction(
    problem_dir: Path,
    round_dir: Path,
    *,
    closure_kind: str,
) -> dict[str, Any]:
    """Freeze a durable handoff and queue checkpoint review after round closure."""

    problem_dir = problem_dir.resolve()
    round_dir = round_dir.resolve()
    manifest_path = round_dir / "round_manifest.json"
    manifest = read_json(manifest_path, expected_type=dict)
    number = int(manifest["round"])
    existing = manifest.get("context_compaction") or {}
    if existing.get("status") == COMPLETED_STATUS:
        _verify_handoff_files(problem_dir, existing)
        return dict(existing)
    if existing.get("status") in PREPARED_STATUSES:
        _verify_handoff_files(problem_dir, existing)
        return dict(existing)

    handoff_dir = problem_dir / "context" / "round-handoffs" / f"round-{number:03d}"
    handoff_dir.mkdir(parents=True, exist_ok=True)
    snapshot_path = handoff_dir / "round_manifest.pre_compaction.json"
    shutil.copy2(manifest_path, snapshot_path)

    state = read_json(problem_dir / "state.json", expected_type=dict)
    state_snapshot_path = handoff_dir / "state.pre_compaction.json"
    shutil.copy2(problem_dir / "state.json", state_snapshot_path)
    goal_path = problem_dir / "contract" / "GOAL.md"
    artifacts = [
        _artifact(problem_dir, problem_dir / state["problem_source"], role="original problem"),
        _artifact(problem_dir, goal_path, role="current mathematical goal"),
        _artifact(problem_dir, snapshot_path, role="closed round manifest snapshot"),
        _artifact(problem_dir, state_snapshot_path, role="global state snapshot"),
    ]
    optional = (
        (round_dir / "05-synthesis" / "synthesis_report.tex", "round synthesis TeX"),
        (round_dir / "05-synthesis" / "synthesis_report.pdf", "round synthesis PDF"),
        (round_dir / "05-synthesis" / "decisions.json", "round decision"),
        (round_dir / "05-synthesis" / "next_round_brief.md", "next-round brief"),
        (round_dir / "gate" / "gate.json", "strict round gate"),
        (round_dir / "gate" / "proof_coverage.json", "exact proof coverage"),
        (problem_dir / "output" / "manifest.json", "cumulative output manifest", False),
        (problem_dir / "output" / "round-evaluations.json", "root round evaluations", False),
        (problem_dir / "output" / "root-synthesis-inputs.json", "root synthesis inputs", False),
        (problem_dir / "portfolio" / "frontier.md", "mathematical frontier", False),
        (problem_dir / "portfolio" / "blocked_routes.md", "blocked routes", False),
    )
    seen = {item["path"] for item in artifacts}
    for item in optional:
        path, role, *mutability = item
        if path.is_file():
            immutable = mutability[0] if mutability else True
            entry = _artifact(problem_dir, path, role=role, immutable=immutable)
            if entry["path"] not in seen:
                artifacts.append(entry)
                seen.add(entry["path"])

    decisions_path = round_dir / "05-synthesis" / "decisions.json"
    decisions = (
        read_json(decisions_path, expected_type=dict)
        if decisions_path.is_file()
        else {}
    )
    evaluation = decisions.get("root_evaluation") or {}
    mathematical_outcome = str(
        evaluation.get("summary")
        or manifest.get("closure_reason")
        or "The round closed without a promoted mathematical result."
    ).strip()
    payload = {
        "schema_version": 2,
        "round": number,
        "closure_kind": closure_kind,
        "round_status": manifest.get("status"),
        "disposition": decisions.get("disposition"),
        "accepted_statement_ids": decisions.get("accepted_statement_ids", []),
        "mathematical_outcome": mathematical_outcome,
        "salvage_note": manifest.get("salvage_note"),
        "root_agent": (state.get("root_agent") or {}).get("working_name"),
        "active_rounds": [
            int(value) for value in state.get("active_rounds", []) if int(value) != number
        ],
        "goal": {
            "path": relative_posix(goal_path, problem_dir),
            "sha256": sha256_file(goal_path),
        },
        "artifacts": artifacts,
        "interactive_command": {
            "command": COMPACT_COMMAND,
            "optional": True,
            "requires_supported_host_operation": True,
        },
        "rehydration_requirements": [
            "reread this handoff and the current mathematical goal",
            "reread live state.json and reconcile it with the frozen global state snapshot",
            "verify every handoff hash before relying on a prior result",
            "preserve evidence states and the unresolved frontier",
            "acknowledge checkpoint review before new round launch; host compaction is optional",
        ],
        "prepared_at": utc_now(),
    }
    json_path = handoff_dir / "handoff.json"
    markdown_path = handoff_dir / "handoff.md"
    write_json(json_path, payload)
    atomic_write_text(markdown_path, _render_handoff(payload))
    record = {
        "round": number,
        "status": PREPARED_STATUS,
        "command": COMPACT_COMMAND,
        "requires_interactive_confirmation": False,
        "checkpoint_protocol_version": 2,
        "next_action": "review_checkpoint",
        "handoff_json": relative_posix(json_path, problem_dir),
        "handoff_json_sha256": sha256_file(json_path),
        "handoff_markdown": relative_posix(markdown_path, problem_dir),
        "handoff_markdown_sha256": sha256_file(markdown_path),
        "prepared_at": payload["prepared_at"],
        "acknowledged_at": None,
        "acknowledged_by": None,
    }
    manifest["context_compaction"] = record
    manifest["updated_at"] = utc_now()
    write_json(manifest_path, manifest)

    pending = {
        int(value) for value in state.setdefault("pending_context_compactions", [])
    }
    pending.add(number)
    state["pending_context_compactions"] = sorted(pending)
    _upsert_state_record(state, record)
    state["updated_at"] = utc_now()
    write_json(problem_dir / "state.json", state)
    return record


def acknowledge_round_compaction(
    problem_dir: Path,
    round_dir: Path,
    *,
    acknowledged_by: str,
    interactive_command_confirmed: bool = False,
    checkpoint_review_confirmed: bool = False,
) -> dict[str, Any]:
    """Record a hash-verified checkpoint review with an optional real host event.

    Both flags are operator attestations, not mechanically observed host events.
    The legacy interactive flag includes its documented post-event rereading
    obligation. Existing frozen handoff files are never rewritten or re-hashed
    to bypass a failed integrity check.
    """

    if not (checkpoint_review_confirmed or interactive_command_confirmed):
        raise DiscoveryProofsError(
            "acknowledgement requires checkpoint review; use --checkpoint-reviewed "
            "after rereading the handoff, live state, and current goal"
        )
    problem_dir = problem_dir.resolve()
    round_dir = round_dir.resolve()
    manifest_path = round_dir / "round_manifest.json"
    manifest = read_json(manifest_path, expected_type=dict)
    number = int(manifest["round"])
    record = dict(manifest.get("context_compaction") or {})
    state_path = problem_dir / "state.json"
    state = read_json(state_path, expected_type=dict)
    root_name = str((state.get("root_agent") or {}).get("working_name") or "")
    if not root_name or acknowledged_by != root_name:
        raise DiscoveryProofsError(
            "checkpoint review must be acknowledged by the configured root agent"
        )
    if record.get("status") == COMPLETED_STATUS:
        _verify_handoff_files(problem_dir, record)
        acknowledgement_path = problem_dir / str(record.get("acknowledgement", ""))
        if (not acknowledgement_path.is_file()
                or sha256_file(acknowledgement_path) != record.get("acknowledgement_sha256")):
            raise DiscoveryProofsError("completed checkpoint acknowledgement is missing or changed")
        return record
    if record.get("status") not in PREPARED_STATUSES or record.get("command") != COMPACT_COMMAND:
        raise DiscoveryProofsError("round has no prepared checkpoint handoff")
    _verify_handoff_files(problem_dir, record)

    handoff = read_json(problem_dir / record["handoff_json"], expected_type=dict)
    if int(handoff.get("round", -1)) != number:
        raise DiscoveryProofsError("handoff identifies a different round")
    artifact_review = []
    for item in handoff.get("artifacts", []):
        artifact_path = problem_dir / str(item.get("path", ""))
        actual_hash = sha256_file(artifact_path) if artifact_path.is_file() else None
        changed = actual_hash != item.get("sha256")
        if item.get("immutable_until_acknowledgement") is True and changed:
            raise DiscoveryProofsError(
                f"immutable handoff artifact changed before checkpoint acknowledgement: {item.get('path')}"
            )
        artifact_review.append({
            "path": item.get("path"),
            "prepared_sha256": item.get("sha256"),
            "current_sha256": actual_hash,
            "changed": changed,
            "immutable_until_acknowledgement": item.get("immutable_until_acknowledgement"),
        })
    acknowledged_at = utc_now()
    ack_path = (
        problem_dir / "context" / "round-handoffs"
        / f"round-{number:03d}" / "acknowledgement.json"
    )
    if ack_path.exists():
        raise DiscoveryProofsError("checkpoint acknowledgement already exists; inspect it before recovery")
    mode = "interactive_compaction_confirmed" if interactive_command_confirmed else "checkpoint_review_only"
    acknowledgement = {
        "schema_version": 2,
        "round": number,
        "completion_mode": mode,
        "command": COMPACT_COMMAND if interactive_command_confirmed else None,
        "interactive_command_confirmed": bool(interactive_command_confirmed),
        "checkpoint_review_confirmed": True,
        "attestation_kind": "operator_attestation",
        "prior_prepared_status": record["status"],
        "handoff_json_sha256": record["handoff_json_sha256"],
        "rehydrated_from": record["handoff_markdown"],
        "live_state_sha256_at_review": sha256_file(state_path),
        "artifact_review": artifact_review,
        "acknowledged_by": acknowledged_by,
        "acknowledged_at": acknowledged_at,
    }
    write_json(ack_path, acknowledgement)
    record.update({
        "status": COMPLETED_STATUS,
        "completed_under_protocol": 2,
        "completion_mode": mode,
        "interactive_command_confirmed": bool(interactive_command_confirmed),
        "checkpoint_review_confirmed": True,
        "acknowledged_at": acknowledged_at,
        "acknowledged_by": acknowledged_by,
        "acknowledgement": relative_posix(ack_path, problem_dir),
        "acknowledgement_sha256": sha256_file(ack_path),
    })
    manifest["context_compaction"] = record
    manifest["updated_at"] = acknowledged_at
    write_json(manifest_path, manifest)
    state["pending_context_compactions"] = [
        value for value in state.setdefault("pending_context_compactions", [])
        if int(value) != number
    ]
    _upsert_state_record(state, record)
    state["updated_at"] = acknowledged_at
    write_json(state_path, state)
    return record


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="action", required=True)
    prepare = subparsers.add_parser("prepare")
    prepare.add_argument("--round-dir", type=Path, required=True)
    prepare.add_argument(
        "--closure-kind",
        choices=("successful", "successful_negative", "non_successful"),
        required=True,
    )
    acknowledge = subparsers.add_parser("acknowledge")
    acknowledge.add_argument("--round-dir", type=Path, required=True)
    acknowledge.add_argument("--acknowledged-by", required=True)
    acknowledge.add_argument(
        "--checkpoint-reviewed", dest="checkpoint_review_confirmed", action="store_true",
        help="attest rereading the handoff, reconciling live state, and preserving the exact goal",
    )
    acknowledge.add_argument(
        "--interactive-command-confirmed", action="store_true",
        help="attest an actual supported host compaction event and subsequent checkpoint review",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        round_dir = args.round_dir.resolve()
        problem_dir = problem_dir_from_round(round_dir)
        if args.action == "prepare":
            record = prepare_round_compaction(
                problem_dir, round_dir, closure_kind=args.closure_kind
            )
        else:
            record = acknowledge_round_compaction(
                problem_dir,
                round_dir,
                acknowledged_by=args.acknowledged_by,
                interactive_command_confirmed=args.interactive_command_confirmed,
                checkpoint_review_confirmed=args.checkpoint_review_confirmed,
            )
        print(json.dumps(record, indent=2, ensure_ascii=False))
        return 0
    except (DiscoveryProofsError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
