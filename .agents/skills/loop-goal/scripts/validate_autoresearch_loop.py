#!/usr/bin/env python3
"""Validate autoresearch loop trace completeness and acceptance evidence."""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import List, Tuple

from _common import (
    REQUIRED_LOOP_DIRS,
    REQUIRED_LOOP_FILES,
    find_loop_dir,
    has_reviewer_pass,
    has_supported_evidence,
    read_json,
    scan_loops,
)
from metric_acceptance import contract_guardrails, metric_acceptance_errors


def validate_loop(loop_dir: Path, strict_accept: bool = True) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    manifest = read_json(loop_dir / "manifest.json", {})
    metrics = read_json(loop_dir / "metrics.json", {})
    for name in REQUIRED_LOOP_FILES:
        if not (loop_dir / name).exists():
            errors.append(f"missing required file: {name}")
    for name in REQUIRED_LOOP_DIRS:
        if not (loop_dir / name).is_dir():
            errors.append(f"missing required directory: {name}/")
    desc_files = [p for p in loop_dir.iterdir() if p.is_file() and p.name.startswith("_")]
    if not desc_files:
        errors.append("missing visible _description file")
    for p in desc_files:
        if len(p.name) > 50:
            errors.append(f"description filename is longer than 50 chars: {p.name}")

    loop_number = manifest.get("loop_number")
    verdict = str(manifest.get("verdict", "pending")).lower()
    verification = str(manifest.get("verification_status", "pending")).lower()
    full_run_required = bool(manifest.get("full_run_required", True))
    run_scale = str(manifest.get("run_scale", "pending")).lower()

    if verdict == "accept" and strict_accept and loop_number != 0:
        if verification != "pass":
            errors.append("accepted loop requires manifest verification_status == pass")
        if full_run_required and run_scale == "smoke":
            errors.append("accepted loop cannot be smoke scale when full_run_required is true")
        try:
            required_guardrails = contract_guardrails(loop_dir / "goal_contract_snapshot.yaml")
        except (OSError, ValueError) as exc:
            errors.append(f"cannot validate frozen contract guardrails: {exc}")
            required_guardrails = []
        errors.extend(metric_acceptance_errors(metrics, required_guardrails))
        if not has_supported_evidence(loop_dir / "evidence_ledger.csv"):
            errors.append("accepted loop needs supported evidence in evidence_ledger.csv")
        if not has_reviewer_pass(loop_dir / "reviewer_log.md"):
            errors.append("accepted loop needs reviewer_log.md with a real PASS or resolved blocker status")
        vtext = (loop_dir / "verification.md").read_text(encoding="utf-8", errors="replace").lower() if (loop_dir / "verification.md").exists() else ""
        if "status: pass" not in vtext and "verification_status: pass" not in vtext and "pass" not in vtext:
            warnings.append("verification.md does not visibly contain a pass status")
    return (not errors, errors + ["warning: " + w for w in warnings])


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate one loop or all autoresearch loops.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--loop", default="latest", help="loop number, folder, latest, or all")
    ap.add_argument("--no-strict-accept", action="store_true")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    loop_dirs = []
    if args.loop == "all":
        for item in scan_loops(root):
            loop_dirs.append(root / item["_path"])
    else:
        loop_dirs.append(find_loop_dir(root, args.loop))
    ok_all = True
    for loop_dir in loop_dirs:
        ok, messages = validate_loop(loop_dir, strict_accept=not args.no_strict_accept)
        status = "PASS" if ok else "FAIL"
        print(f"{status}: {loop_dir}")
        for msg in messages:
            print(f"  - {msg}")
        ok_all = ok_all and ok
    return 0 if ok_all else 2


if __name__ == "__main__":
    raise SystemExit(main())
