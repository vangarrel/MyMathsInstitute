#!/usr/bin/env python3
"""Promote only a currently passing canonical programme synthesis and close the goal."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from _common import DiscoveryProofsError, compile_tex_file, read_json, relative_posix, sha256_file, utc_now, write_json
from build_output_index import build_index


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem-dir", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=240)
    parser.add_argument("--replace", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        problem_dir = args.problem_dir.resolve()
        root = problem_dir / "programme-synthesis"
        gate = read_json(root / "gate" / "gate.json", expected_type=dict)
        if gate.get("mode") != "programme_strict" or gate.get("passed") is not True or gate.get("promotion_allowed") is not True:
            raise DiscoveryProofsError("programme synthesis has not passed its independent strict gate")
        source = root / "canonical" / "synthesis.tex"
        digest = sha256_file(source)
        if digest != gate.get("canonical_synthesis_hash"):
            raise DiscoveryProofsError("programme synthesis changed after validation")
        state_path = problem_dir / "state.json"
        state = read_json(state_path, expected_type=dict)
        if state.get("active_rounds"):
            raise DiscoveryProofsError("cannot promote or close the programme while rounds remain active")
        if state.get("pending_context_compactions"):
            raise DiscoveryProofsError(
                "cannot promote or close the programme before every end-of-round checkpoint is reviewed and acknowledged"
            )
        audit_hashes = gate.get("audit_hashes", {})
        if not audit_hashes:
            raise DiscoveryProofsError("programme gate lacks audit-artifact hashes")
        for relative, expected in audit_hashes.items():
            audited = problem_dir / relative
            if not audited.is_file() or sha256_file(audited) != expected:
                raise DiscoveryProofsError(f"programme audit artifact changed after validation: {relative}")
        for relative, expected in gate.get("input_hashes", {}).items():
            synthesis_input = problem_dir / relative
            if not synthesis_input.is_file() or sha256_file(synthesis_input) != expected:
                raise DiscoveryProofsError(
                    f"programme synthesis input changed after validation: {relative}"
                )
        destination = problem_dir / "output" / "synthesis"
        if destination.exists() and any(destination.iterdir()):
            if not args.replace:
                raise DiscoveryProofsError("output/synthesis is nonempty; use --replace after revalidation")
            shutil.rmtree(destination)
        destination.mkdir(parents=True, exist_ok=True)
        copies = {
            source: destination / "synthesis.tex",
            root / "canonical" / "references.bib": destination / "references.bib",
            root / "canonical" / "claim_ledger.json": destination / "claim_ledger.json",
            root / "canonical" / "source_scope.json": destination / "source_scope.json",
            root / "canonical" / "proof_coverage.json": destination / "proof_coverage.json",
            root / "canonical" / "canonical.json": destination / "canonical.json",
            root / "critique" / "critic_report.tex": destination / "critic_report.tex",
            root / "critique" / "fresh" / "fresh_report.tex": destination / "fresh_report.tex",
            root / "critique" / "verdict.json": destination / "verdict.json",
            root / "gate" / "gate.json": destination / "gate.json",
            problem_dir / "output" / "root-synthesis-inputs.json": destination / "root-synthesis-inputs.json",
            problem_dir / "output" / "round-evaluations.json": destination / "round-evaluations.json",
            problem_dir / "output" / "round-evaluations.md": destination / "round-evaluations.md",
        }
        for old, new in copies.items():
            if not old.is_file():
                raise DiscoveryProofsError(f"missing programme synthesis artifact: {old}")
            shutil.copy2(old, new)
        if sha256_file(destination / "synthesis.tex") != digest:
            raise DiscoveryProofsError("promoted programme synthesis differs from canonical input")
        compiled = compile_tex_file(destination / "synthesis.tex", output_dir=destination, timeout=args.timeout)
        if not compiled.get("passed"):
            raise DiscoveryProofsError("promoted programme synthesis failed compilation")
        provenance = {
            "schema_version": 1,
            "status": "verified_programme_synthesis",
            "target_status": gate.get("target_status"),
            "canonical_synthesis_hash": digest,
            "compiled_pdf_sha256": compiled.get("pdf_sha256"),
            "compiled_from_tex_sha256": compiled.get("tex_sha256_after"),
            "compiled_pdf_bytes": compiled.get("pdf_bytes"),
            "fresh_compile": compiled.get("fresh_build"),
            "input_hashes": gate.get("input_hashes", {}),
            "root_input_manifest_sha256": gate.get("root_input_manifest_sha256"),
            "root_input_set_sha256": gate.get("root_input_set_sha256"),
            "proof_coverage_manifest_sha256": gate.get(
                "proof_coverage_manifest_sha256"
            ),
            "promoted_at": utc_now(),
        }
        write_json(destination / "provenance.json", provenance)
        entry = {
            "tex": relative_posix(destination / "synthesis.tex", problem_dir),
            "pdf": relative_posix(destination / "synthesis.pdf", problem_dir),
            "canonical_synthesis_hash": digest,
            "compiled_pdf_sha256": compiled.get("pdf_sha256"),
            "compiled_from_tex_sha256": compiled.get("tex_sha256_after"),
            "compiled_pdf_bytes": compiled.get("pdf_bytes"),
            "fresh_compile": compiled.get("fresh_build"),
            "target_status": gate.get("target_status"),
            "status": "current",
            "root_input_manifest_sha256": gate.get("root_input_manifest_sha256"),
            "root_input_set_sha256": gate.get("root_input_set_sha256"),
            "proof_coverage_manifest_sha256": gate.get(
                "proof_coverage_manifest_sha256"
            ),
            "promoted_at": provenance["promoted_at"],
        }
        output_path = problem_dir / "output" / "manifest.json"
        output = read_json(output_path, expected_type=dict)
        output["programme_synthesis"] = entry
        output["synthesis"] = entry
        output["updated_at"] = utc_now()
        write_json(output_path, output)
        state["goal_status"] = "complete"
        state["programme_synthesis_status"] = "current"
        state["status"] = "solved_complete" if state.get("target_solved") else "substantial_progress_complete"
        state["completed_at"] = utc_now()
        state["updated_at"] = utc_now()
        write_json(state_path, state)
        index = build_index(problem_dir, timeout=args.timeout)
        print(json.dumps({"programme_synthesis": entry, "index": index, "goal_status": "complete"}, indent=2))
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
