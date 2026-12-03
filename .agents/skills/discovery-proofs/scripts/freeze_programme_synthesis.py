#!/usr/bin/env python3
"""Compile and freeze the root synthesis against all promoted round inputs."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

from _common import (
    DiscoveryProofsError,
    compile_tex_file,
    extract_audited_payload,
    read_json,
    relative_posix,
    sha256_bytes,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
)
from maintain_root_synthesis import verify_root_input_manifest

PLACEHOLDERS = [re.compile(r"@@[A-Z0-9_]+@@"), re.compile(r"\b(?:TODO|TBD|FIXME)\b", re.IGNORECASE)]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem-dir", type=Path, required=True)
    parser.add_argument("--target-status", choices=("solved", "substantial_progress"), required=True)
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        problem_dir = args.problem_dir.resolve()
        state = read_json(problem_dir / "state.json", expected_type=dict)
        if state.get("active_rounds"):
            raise DiscoveryProofsError("close all active rounds before freezing the programme synthesis")
        if state.get("pending_context_compactions"):
            raise DiscoveryProofsError(
                "review and acknowledge every end-of-round checkpoint before freezing the programme synthesis"
            )
        if args.target_status == "solved" and state.get("target_solved") is not True:
            raise DiscoveryProofsError("programme synthesis may say solved only after a verified target proof")
        root = problem_dir / "programme-synthesis"
        canonical = root / "canonical"
        tex_path = canonical / "synthesis.tex"
        metadata_path = canonical / "canonical.json"
        metadata = read_json(metadata_path, expected_type=dict)
        prior_digest = metadata.get("synthesis_sha256") or metadata.get("previous_synthesis_sha256")
        if metadata.get("frozen") and not args.force:
            raise DiscoveryProofsError("programme synthesis is already frozen")
        text = tex_path.read_text(encoding="utf-8")
        markers = sorted({m.group(0) for pattern in PLACEHOLDERS for m in pattern.finditer(text)})
        if markers:
            raise DiscoveryProofsError(f"programme synthesis contains unresolved placeholders: {markers}")
        root_inputs = verify_root_input_manifest(problem_dir)
        root_manifest = root_inputs["manifest"]
        round_entries = root_manifest.get("round_syntheses", [])
        if not round_entries:
            raise DiscoveryProofsError("final synthesis requires at least one promoted successful round")
        input_hashes: dict[str, str] = {}
        for entry in round_entries:
            path = problem_dir / entry["tex"]
            digest = sha256_file(path)
            if digest != entry.get("tex_sha256"):
                raise DiscoveryProofsError(f"promoted round synthesis changed: {path}")
            input_hashes[relative_posix(path, problem_dir)] = digest
            coverage_path = problem_dir / entry["proof_coverage"]
            coverage_digest = sha256_file(coverage_path)
            if coverage_digest != entry.get("proof_coverage_sha256"):
                raise DiscoveryProofsError(
                    f"promoted round proof-coverage manifest changed: {coverage_path}"
                )
            input_hashes[relative_posix(coverage_path, problem_dir)] = coverage_digest
        synthesis_bytes = tex_path.read_bytes()
        coverage_entries: list[dict[str, object]] = []
        for entry in root_manifest.get("accepted_proofs", []):
            path = problem_dir / entry["proof_tex"]
            digest = sha256_file(path)
            if digest != entry.get("canonical_tex_sha256"):
                raise DiscoveryProofsError(f"accepted proof changed: {path}")
            input_hashes[relative_posix(path, problem_dir)] = digest
            payload = extract_audited_payload(path, entry["statement_id"])
            payload_hash = sha256_bytes(payload)
            if payload_hash != entry.get("audited_payload_sha256"):
                raise DiscoveryProofsError(
                    f"accepted proof payload changed: {entry['statement_id']}"
                )
            occurrences = synthesis_bytes.count(payload)
            if occurrences != 1:
                raise DiscoveryProofsError(
                    "programme synthesis must embed exactly one byte-identical complete audited "
                    f"payload for {entry['statement_id']}; found {occurrences}"
                )
            exact_statement = str(entry.get("exact_statement_tex", ""))
            exact_statement_hash = str(entry.get("exact_statement_sha256", ""))
            if not exact_statement or sha256_text(exact_statement) != exact_statement_hash:
                raise DiscoveryProofsError(
                    f"root input has no valid exact statement for {entry['statement_id']}"
                )
            exact_statement_occurrences = text.count(exact_statement)
            if exact_statement_occurrences < 1:
                raise DiscoveryProofsError(
                    f"programme synthesis omits the exact registered statement {entry['statement_id']}"
                )
            coverage_entries.append(
                {
                    "statement_id": entry["statement_id"],
                    "canonical_proof_path": entry["proof_tex"],
                    "canonical_proof_sha256": digest,
                    "audited_payload_sha256": payload_hash,
                    "audited_payload_bytes": len(payload),
                    "exact_statement_sha256": exact_statement_hash,
                    "exact_statement_occurrences": exact_statement_occurrences,
                    "precise_statement_included": True,
                    "inclusion_mode": "embedded_exact_bytes",
                    "occurrences": occurrences,
                }
            )
        evaluations = root_manifest["round_evaluations"]
        input_hashes[evaluations["json_path"]] = evaluations["json_sha256"]
        input_hashes[evaluations["markdown_path"]] = evaluations["markdown_sha256"]
        original = root_manifest["original_problem"]
        current_goal = root_manifest["current_goal"]
        input_hashes[original["path"]] = original["sha256"]
        input_hashes[current_goal["path"]] = current_goal["sha256"]
        input_hashes[root_inputs["path"]] = root_inputs["sha256"]
        omitted = [digest for digest in input_hashes.values() if digest not in text]
        if omitted:
            raise DiscoveryProofsError("programme synthesis must print every promoted input hash it integrates")
        compiled = compile_tex_file(tex_path, output_dir=canonical)
        if not compiled["passed"]:
            raise DiscoveryProofsError("programme synthesis failed compilation")
        digest = sha256_file(tex_path)
        proof_coverage = {
            "schema_version": 1,
            "scope": "programme",
            "synthesis_path": relative_posix(tex_path, problem_dir),
            "synthesis_sha256": digest,
            "root_input_manifest": root_inputs["path"],
            "root_input_manifest_sha256": root_inputs["sha256"],
            "root_input_set_sha256": root_inputs["input_set_sha256"],
            "complete_proof_requirement": "exact marker-delimited audited payload",
            "entries": coverage_entries,
            "passed": True,
            "errors": [],
        }
        proof_coverage_path = canonical / "proof_coverage.json"
        write_json(proof_coverage_path, proof_coverage)
        snapshot = canonical / "snapshots" / f"synthesis-{digest}.tex"
        shutil.copy2(tex_path, snapshot)
        ledger = read_json(canonical / "claim_ledger.json", expected_type=dict)
        ledger["canonical_synthesis_hash"] = digest
        ledger["updated_at"] = utc_now()
        write_json(canonical / "claim_ledger.json", ledger)
        scope = read_json(canonical / "source_scope.json", expected_type=dict)
        scope["canonical_synthesis_hash"] = digest
        scope["entries"] = [
            {"path": path, "sha256": value, "load_bearing": True} for path, value in sorted(input_hashes.items())
        ]
        scope["updated_at"] = utc_now()
        write_json(canonical / "source_scope.json", scope)
        metadata.update(
            {
                "frozen": True,
                "target_status": args.target_status,
                "synthesis_sha256": digest,
                "snapshot_path": relative_posix(snapshot, problem_dir),
                "input_hashes": input_hashes,
                "root_input_manifest_sha256": root_inputs["sha256"],
                "root_input_set_sha256": root_inputs["input_set_sha256"],
                "proof_coverage_manifest_sha256": sha256_file(proof_coverage_path),
                "compile_result": compiled,
                "frozen_at": utc_now(),
            }
        )
        write_json(metadata_path, metadata)
        for report in (root / "critique" / "critic_report.tex", root / "critique" / "fresh" / "fresh_report.tex"):
            report_text = report.read_text(encoding="utf-8").replace("UNFROZEN", digest)
            if prior_digest:
                report_text = report_text.replace(str(prior_digest), digest)
            report.write_text(report_text, encoding="utf-8")
        verdict_path = root / "critique" / "verdict.json"
        verdict = read_json(verdict_path, expected_type=dict)
        verdict["canonical_synthesis_hash"] = digest
        verdict["input_hashes"] = input_hashes
        if prior_digest and prior_digest != digest:
            verdict.update(
                {
                    "critic_teams": [],
                    "consensus": "pending",
                    "fresh_critic": "pending",
                    "fresh_critic_agent": None,
                    "fresh_critic_independent": False,
                    "fatal_findings_open": [],
                    "major_findings_open": [],
                    "source_scope_passed": False,
                    "claim_ledger_passed": False,
                }
            )
        verdict["updated_at"] = utc_now()
        write_json(verdict_path, verdict)
        print(
            json.dumps(
                {
                    "canonical_synthesis_hash": digest,
                    "snapshot": str(snapshot),
                    "input_hashes": input_hashes,
                    "root_input_manifest_sha256": root_inputs["sha256"],
                    "root_input_set_sha256": root_inputs["input_set_sha256"],
                    "proof_coverage_manifest": relative_posix(proof_coverage_path, problem_dir),
                    "proof_coverage_manifest_sha256": sha256_file(proof_coverage_path),
                },
                indent=2,
            )
        )
        return 0
    except (DiscoveryProofsError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
