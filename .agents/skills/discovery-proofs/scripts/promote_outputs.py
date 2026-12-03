#!/usr/bin/env python3
"""Promote strict-gate proof capsules to cumulative compiled user-facing output."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

from _common import (
    DiscoveryProofsError,
    compile_tex_file,
    extract_audited_payload,
    find_by_id,
    problem_dir_from_round,
    read_json,
    relative_posix,
    sha256_file,
    sha256_bytes,
    slugify,
    utc_now,
    write_json,
)
from build_output_index import build_index
from maintain_root_synthesis import (
    invalidate_frozen_programme_synthesis,
    refresh_root_input_manifest,
    upsert_round_evaluation,
)
from round_compaction import prepare_round_compaction


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--round-dir", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=240)
    parser.add_argument("--replace", action="store_true")
    return parser.parse_args()


def clear_or_create(path: Path, *, replace: bool) -> None:
    if path.exists() and any(path.iterdir()):
        if not replace:
            raise DiscoveryProofsError(f"output destination already exists: {path}")
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def copy_artifact(source: Path, destination: Path) -> None:
    if not source.is_file():
        raise DiscoveryProofsError(f"missing promotion source: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def promote_statement(
    problem_dir: Path,
    round_dir: Path,
    statement: dict[str, Any],
    gate_result: dict[str, Any],
    *,
    timeout: int,
    replace: bool,
) -> dict[str, Any]:
    statement_id = statement["statement_id"]
    proof_dir = round_dir / "03-proof" / "statements" / statement_id / "canonical"
    critic_dir = round_dir / "04-critique" / "statements" / statement_id
    proof_hash = gate_result["canonical_proof_hash"]
    destination = (
        problem_dir
        / "output"
        / "accepted"
        / f"{statement_id}-{slugify(statement['title'])}"
    )
    clear_or_create(destination, replace=replace)
    copies = {
        proof_dir / "proof.tex": destination / "proof.tex",
        proof_dir / "references.bib": destination / "references.bib",
        proof_dir / "claim_ledger.json": destination / "claim_ledger.json",
        proof_dir / "source_scope.json": destination / "source_scope.json",
        proof_dir / "canonical.json": destination / "canonical.json",
        critic_dir / "critic_report.tex": destination / "critic_report.tex",
        critic_dir / "verdict.json": destination / "verdict.json",
        critic_dir / "fresh" / "fresh_report.tex": destination / "fresh_report.tex",
    }
    for source, target in copies.items():
        copy_artifact(source, target)
    if sha256_file(destination / "proof.tex") != proof_hash:
        raise DiscoveryProofsError(f"promoted proof differs from canonical snapshot for {statement_id}")
    payload = extract_audited_payload(destination / "proof.tex", statement_id)
    payload_hash = sha256_bytes(payload)
    if payload_hash != gate_result.get("audited_payload_sha256"):
        raise DiscoveryProofsError(
            f"promoted proof payload differs from the audited payload for {statement_id}"
        )

    proof_compile = compile_tex_file(
        destination / "proof.tex", output_dir=destination, timeout=timeout, clean_aux=True
    )
    critic_compile = compile_tex_file(
        destination / "critic_report.tex", output_dir=destination, timeout=timeout, clean_aux=True
    )
    fresh_compile = compile_tex_file(
        destination / "fresh_report.tex", output_dir=destination, timeout=timeout, clean_aux=True
    )
    if not all(result["passed"] for result in (proof_compile, critic_compile, fresh_compile)):
        raise DiscoveryProofsError(f"promoted artifacts failed compilation for {statement_id}")
    if sha256_file(destination / "proof.tex") != proof_hash:
        raise DiscoveryProofsError(f"compilation altered promoted proof TeX for {statement_id}")

    metadata = read_json(proof_dir / "canonical.json", expected_type=dict)
    provenance = {
        "schema_version": 1,
        "statement_id": statement_id,
        "status": statement["status"],
        "source_round": int(round_dir.name.split("-")[-1]),
        "canonical_tex_sha256": proof_hash,
        "audited_payload_sha256": payload_hash,
        "audited_payload_bytes": len(payload),
        "exact_statement_tex": statement["exact_statement_tex"],
        "exact_statement_sha256": statement["exact_statement_sha256"],
        "promoted_tex_sha256": sha256_file(destination / "proof.tex"),
        "source_hashes": metadata.get("source_hashes", {}),
        "consensus_verdict_path": relative_posix(critic_dir / "verdict.json", problem_dir),
        "fresh_verdict_path": relative_posix(critic_dir / "fresh" / "fresh_report.tex", problem_dir),
        "compiled_pdf_sha256": proof_compile["pdf_sha256"],
        "compiled_from_tex_sha256": proof_compile["tex_sha256_after"],
        "compiled_pdf_bytes": proof_compile["pdf_bytes"],
        "fresh_compile": proof_compile["fresh_build"],
        "critic_pdf_sha256": critic_compile["pdf_sha256"],
        "fresh_report_pdf_sha256": fresh_compile["pdf_sha256"],
        "promoted_at": utc_now(),
    }
    write_json(destination / "provenance.json", provenance)
    return {
        "statement_id": statement_id,
        "title": statement["title"],
        "status": statement["status"],
        "directory": relative_posix(destination, problem_dir),
        "proof_tex": relative_posix(destination / "proof.tex", problem_dir),
        "proof_pdf": relative_posix(destination / "proof.pdf", problem_dir),
        "canonical_tex_sha256": proof_hash,
        "audited_payload_sha256": payload_hash,
        "exact_statement_tex": statement["exact_statement_tex"],
        "exact_statement_sha256": statement["exact_statement_sha256"],
        "compiled_pdf_sha256": proof_compile["pdf_sha256"],
        "compiled_from_tex_sha256": proof_compile["tex_sha256_after"],
        "compiled_pdf_bytes": proof_compile["pdf_bytes"],
        "fresh_compile": proof_compile["fresh_build"],
        "source_round": int(round_dir.name.split("-")[-1]),
        "promoted_at": provenance["promoted_at"],
    }


def promote_solution(
    problem_dir: Path,
    accepted_entry: dict[str, Any],
    *,
    timeout: int,
    replace: bool,
) -> dict[str, Any]:
    accepted_dir = problem_dir / accepted_entry["directory"]
    solution_dir = problem_dir / "output" / "solution"
    clear_or_create(solution_dir, replace=replace)
    mapping = {
        accepted_dir / "proof.tex": solution_dir / "solution.tex",
        accepted_dir / "references.bib": solution_dir / "references.bib",
        accepted_dir / "claim_ledger.json": solution_dir / "claim_ledger.json",
        accepted_dir / "source_scope.json": solution_dir / "source_scope.json",
        accepted_dir / "critic_report.tex": solution_dir / "critic_report.tex",
        accepted_dir / "verdict.json": solution_dir / "verdict.json",
        accepted_dir / "fresh_report.tex": solution_dir / "fresh_report.tex",
        accepted_dir / "provenance.json": solution_dir / "source_provenance.json",
    }
    for source, target in mapping.items():
        copy_artifact(source, target)
    proof_hash = accepted_entry["canonical_tex_sha256"]
    if sha256_file(solution_dir / "solution.tex") != proof_hash:
        raise DiscoveryProofsError("solution TeX is not byte-identical to the accepted target proof")
    result = compile_tex_file(
        solution_dir / "solution.tex", output_dir=solution_dir, timeout=timeout, clean_aux=True
    )
    if not result["passed"]:
        raise DiscoveryProofsError("solution compilation failed")
    provenance = {
        "schema_version": 1,
        "statement_id": accepted_entry["statement_id"],
        "status": "verified_solution",
        "canonical_tex_sha256": proof_hash,
        "promoted_tex_sha256": sha256_file(solution_dir / "solution.tex"),
        "compiled_pdf_sha256": result["pdf_sha256"],
        "compiled_from_tex_sha256": result["tex_sha256_after"],
        "compiled_pdf_bytes": result["pdf_bytes"],
        "fresh_compile": result["fresh_build"],
        "promoted_at": utc_now(),
    }
    write_json(solution_dir / "provenance.json", provenance)
    return {
        "statement_id": accepted_entry["statement_id"],
        "tex": relative_posix(solution_dir / "solution.tex", problem_dir),
        "pdf": relative_posix(solution_dir / "solution.pdf", problem_dir),
        "canonical_tex_sha256": proof_hash,
        "compiled_pdf_sha256": result["pdf_sha256"],
        "promoted_at": provenance["promoted_at"],
    }


def promote_round_synthesis(
    problem_dir: Path,
    round_dir: Path,
    gate: dict[str, Any],
    *,
    timeout: int,
    replace: bool,
) -> dict[str, Any]:
    number = int(round_dir.name.split("-")[-1])
    source = round_dir / "05-synthesis" / "synthesis_report.tex"
    if not source.is_file():
        raise DiscoveryProofsError("successful round lacks synthesis_report.tex")
    source_hash = sha256_file(source)
    if gate.get("synthesis_tex_sha256") != source_hash:
        raise DiscoveryProofsError(
            "round synthesis changed after strict validation; rerun the gate"
        )
    coverage_source = problem_dir / str(gate.get("proof_coverage_manifest", ""))
    if (
        not coverage_source.is_file()
        or sha256_file(coverage_source) != gate.get("proof_coverage_manifest_sha256")
    ):
        raise DiscoveryProofsError(
            "round proof-coverage manifest is missing or changed after strict validation"
        )
    root_destination = problem_dir / "output" / "round-syntheses"
    root_destination.mkdir(parents=True, exist_ok=True)
    destination_dir = root_destination / f"round-{number:03d}"
    clear_or_create(destination_dir, replace=replace)
    destination = destination_dir / "synthesis.tex"
    coverage_destination = destination_dir / "proof_coverage.json"
    copy_artifact(source, destination)
    copy_artifact(coverage_source, coverage_destination)
    if sha256_file(destination) != source_hash:
        raise DiscoveryProofsError("promoted round synthesis differs from audited source")
    if sha256_file(coverage_destination) != gate.get("proof_coverage_manifest_sha256"):
        raise DiscoveryProofsError("promoted round proof-coverage manifest differs from its gate")
    round_bib = round_dir / "05-synthesis" / "references.bib"
    shared_bib = round_bib if round_bib.is_file() else problem_dir / "output" / "references.bib"
    if shared_bib.is_file():
        copy_artifact(shared_bib, destination_dir / "references.bib")
    compiled = compile_tex_file(
        destination, output_dir=destination_dir, timeout=timeout, clean_aux=True
    )
    if not compiled["passed"]:
        raise DiscoveryProofsError("promoted round synthesis failed compilation")
    if sha256_file(destination) != source_hash:
        raise DiscoveryProofsError("compilation altered the promoted round synthesis TeX")
    proof_hashes = {
        result["statement_id"]: result["canonical_proof_hash"]
        for result in gate.get("checks", {}).get("accepted_statements", {}).get("results", [])
    }
    provenance_path = destination_dir / "provenance.json"
    provenance = {
        "schema_version": 1,
        "round": number,
        "status": "successful_round_synthesis",
        "source_path": relative_posix(source, problem_dir),
        "source_tex_sha256": source_hash,
        "promoted_tex_sha256": sha256_file(destination),
        "compiled_pdf_sha256": compiled["pdf_sha256"],
        "compiled_from_tex_sha256": compiled["tex_sha256_after"],
        "compiled_pdf_bytes": compiled["pdf_bytes"],
        "fresh_compile": compiled["fresh_build"],
        "accepted_statement_ids": gate.get("accepted_statement_ids", []),
        "canonical_proof_hashes": proof_hashes,
        "proof_coverage_path": relative_posix(coverage_destination, problem_dir),
        "proof_coverage_sha256": sha256_file(coverage_destination),
        "promoted_at": utc_now(),
    }
    write_json(provenance_path, provenance)
    return {
        "round": number,
        "tex": relative_posix(destination, problem_dir),
        "pdf": relative_posix(destination.with_suffix(".pdf"), problem_dir),
        "provenance": relative_posix(provenance_path, problem_dir),
        "proof_coverage": relative_posix(coverage_destination, problem_dir),
        "proof_coverage_sha256": sha256_file(coverage_destination),
        "tex_sha256": source_hash,
        "pdf_sha256": compiled["pdf_sha256"],
        "compiled_from_tex_sha256": compiled["tex_sha256_after"],
        "compiled_pdf_bytes": compiled["pdf_bytes"],
        "fresh_compile": compiled["fresh_build"],
        "accepted_statement_ids": gate.get("accepted_statement_ids", []),
        "promoted_at": provenance["promoted_at"],
    }


def main() -> int:
    args = parse_args()
    try:
        round_dir = args.round_dir.resolve()
        problem_dir = problem_dir_from_round(round_dir)
        gate = read_json(round_dir / "gate" / "gate.json", expected_type=dict)
        if gate.get("mode") != "strict" or gate.get("passed") is not True:
            raise DiscoveryProofsError("round has not passed the strict validation gate")
        if gate.get("promotion_allowed") is not True:
            raise DiscoveryProofsError("round disposition does not permit promotion")
        decisions = read_json(round_dir / "05-synthesis" / "decisions.json", expected_type=dict)
        registry = read_json(
            problem_dir / "portfolio" / "statement_registry.json", expected_type=dict
        )
        statements = registry.get("statements", [])
        gate_results = {
            result["statement_id"]: result
            for result in gate.get("checks", {}).get("accepted_statements", {}).get("results", [])
        }
        output_manifest_path = problem_dir / "output" / "manifest.json"
        output_manifest = read_json(output_manifest_path, expected_type=dict)
        existing = {
            entry.get("statement_id"): entry for entry in output_manifest.get("accepted", [])
        }
        promoted: list[dict[str, Any]] = []
        for statement_id in gate.get("accepted_statement_ids", []):
            statement = find_by_id(statements, "statement_id", statement_id)
            if statement_id not in gate_results or not gate_results[statement_id].get("passed"):
                raise DiscoveryProofsError(f"gate lacks a passing result for {statement_id}")
            prior = existing.get(statement_id)
            if (
                prior
                and prior.get("canonical_tex_sha256")
                == gate_results[statement_id]["canonical_proof_hash"]
                and prior.get("audited_payload_sha256")
                == gate_results[statement_id].get("audited_payload_sha256")
            ):
                promoted.append(prior)
                continue
            if prior and not args.replace:
                raise DiscoveryProofsError(
                    f"statement {statement_id} was already promoted with a different hash; use --replace only after revalidation"
                )
            entry = promote_statement(
                problem_dir,
                round_dir,
                statement,
                gate_results[statement_id],
                timeout=args.timeout,
                replace=args.replace or bool(prior),
            )
            existing[statement_id] = entry
            promoted.append(entry)

        output_manifest["accepted"] = sorted(existing.values(), key=lambda item: item["statement_id"])
        number = int(round_dir.name.split("-")[-1])
        round_syntheses = {
            int(entry.get("round")): entry
            for entry in output_manifest.get("round_syntheses", [])
            if entry.get("round") is not None
        }
        source_synthesis_hash = sha256_file(
            round_dir / "05-synthesis" / "synthesis_report.tex"
        )
        prior_round_synthesis = round_syntheses.get(number)
        source_coverage_hash = gate.get("proof_coverage_manifest_sha256")
        if (
            prior_round_synthesis
            and prior_round_synthesis.get("tex_sha256") == source_synthesis_hash
            and prior_round_synthesis.get("proof_coverage_sha256") == source_coverage_hash
        ):
            round_synthesis = prior_round_synthesis
        else:
            if prior_round_synthesis and not args.replace:
                raise DiscoveryProofsError(
                    "round synthesis was already promoted with a different hash; use --replace only after revalidation"
                )
            round_synthesis = promote_round_synthesis(
                problem_dir,
                round_dir,
                gate,
                timeout=args.timeout,
                replace=args.replace or bool(prior_round_synthesis),
            )
            round_syntheses[number] = round_synthesis
        output_manifest["round_syntheses"] = [
            round_syntheses[key] for key in sorted(round_syntheses)
        ]
        solution = None
        if decisions.get("disposition") == "solved":
            solution_id = decisions.get("solution_statement_id")
            accepted_entry = next(
                (entry for entry in output_manifest["accepted"] if entry["statement_id"] == solution_id),
                None,
            )
            if accepted_entry is None:
                raise DiscoveryProofsError("verified target is not present in accepted output")
            solution = promote_solution(
                problem_dir,
                accepted_entry,
                timeout=args.timeout,
                replace=args.replace or bool(output_manifest.get("solution")),
            )
            output_manifest["solution"] = solution
            output_manifest["target_solved"] = True
        output_manifest["updated_at"] = utc_now()
        write_json(output_manifest_path, output_manifest)

        root_evaluation = upsert_round_evaluation(
            problem_dir,
            round_dir,
            round_synthesis,
            gate,
            decisions,
            statements,
        )
        root_inputs = refresh_root_input_manifest(problem_dir)
        invalidation = (
            invalidate_frozen_programme_synthesis(
                problem_dir,
                round_number=number,
                root_input_manifest_sha256=root_inputs["sha256"],
                input_set_sha256=root_inputs["input_set_sha256"],
            )
            if root_inputs["changed"]
            else {"invalidated": False, "reason": "root synthesis input set is unchanged"}
        )
        if root_inputs["changed"] and output_manifest.get("programme_synthesis"):
            stale_at = utc_now()
            for key in ("programme_synthesis", "synthesis"):
                entry = output_manifest.get(key)
                if isinstance(entry, dict):
                    entry["status"] = "stale_due_to_new_round_inputs"
                    entry["stale_since_round"] = number
                    entry["stale_at"] = stale_at
            output_manifest["updated_at"] = stale_at
            write_json(output_manifest_path, output_manifest)

        best_dir = problem_dir / "best" / f"round-{int(round_dir.name.split('-')[-1]):03d}"
        if best_dir.exists():
            shutil.rmtree(best_dir)
        best_dir.mkdir(parents=True, exist_ok=True)
        for source in (
            round_dir / "gate" / "gate.json",
            round_dir / "gate" / "proof_coverage.json",
            round_dir / "05-synthesis" / "decisions.json",
            round_dir / "05-synthesis" / "synthesis_report.tex",
            round_dir / "05-synthesis" / "portfolio_updates.json",
            round_dir / "05-synthesis" / "next_round_brief.md",
        ):
            copy_artifact(source, best_dir / source.name)

        state_path = problem_dir / "state.json"
        state = read_json(state_path, expected_type=dict)
        if number not in state.setdefault("accepted_rounds", []):
            state["accepted_rounds"].append(number)
        state["active_rounds"] = [
            value for value in state.setdefault("active_rounds", []) if int(value) != number
        ]
        closed_rounds = state.setdefault("closed_rounds", [])
        if not any(int(entry.get("round", -1)) == number for entry in closed_rounds):
            closure_status = (
                "successful_negative"
                if decisions.get("disposition") == "promote_negative_progress"
                else "successful"
            )
            closed_rounds.append(
                {
                    "round": number,
                    "status": closure_status,
                    "disposition": decisions.get("disposition"),
                    "closed_at": utc_now(),
                }
            )
        target_solved = bool(state.get("target_solved") or solution)
        state["status"] = (
            "solved"
            if target_solved
            else "rounds_active_with_verified_progress"
            if state.get("active_rounds")
            else "verified_progress"
        )
        state["target_solved"] = target_solved
        if invalidation.get("invalidated") or (
            root_inputs["changed"] and output_manifest.get("programme_synthesis")
        ):
            state["goal_status"] = "active"
            state["programme_synthesis_status"] = "stale_due_to_new_round_inputs"
            state["programme_synthesis_reopened_at"] = utc_now()
        elif state.get("goal_status") == "complete":
            state["status"] = (
                "solved_complete"
                if target_solved
                else "substantial_progress_complete"
            )
        state["updated_at"] = utc_now()
        write_json(state_path, state)

        index = build_index(problem_dir, timeout=args.timeout)
        closure_kind = (
            "successful_negative"
            if decisions.get("disposition") == "promote_negative_progress"
            else "successful"
        )
        compaction = prepare_round_compaction(
            problem_dir, round_dir, closure_kind=closure_kind
        )
        result = {
            "round": number,
            "promoted": promoted,
            "round_synthesis": round_synthesis,
            "root_evaluation": root_evaluation,
            "root_synthesis_inputs": {
                key: root_inputs[key]
                for key in ("path", "sha256", "input_set_sha256", "changed")
            },
            "programme_synthesis_invalidation": invalidation,
            "solution": solution,
            "index": index,
            "context_compaction": compaction,
            "next_action": "review_checkpoint",
            "next_interactive_action": None,
        }
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
