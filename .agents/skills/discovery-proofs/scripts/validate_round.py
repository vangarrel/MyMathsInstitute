#!/usr/bin/env python3
"""Validate one full discovery-proofs round and write a strict hash-bound gate."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from _common import (
    DiscoveryProofsError,
    SHA256_RE,
    compile_tex_file,
    extract_audited_payload,
    find_by_id,
    problem_dir_from_round,
    read_json,
    relative_posix,
    sha256_file,
    sha256_bytes,
    sha256_text,
    utc_now,
    write_json,
)
from maintain_root_synthesis import validate_root_evaluation
from formal_binding import validate_formal_binding

PLACEHOLDER_PATTERNS = [
    re.compile(r"@@[A-Z0-9_]+@@"),
    re.compile(r"\bTODO\b", re.IGNORECASE),
    re.compile(r"\bTBD\b", re.IGNORECASE),
    re.compile(r"\bFIXME\b", re.IGNORECASE),
    re.compile(r"proof\s+to\s+be\s+supplied", re.IGNORECASE),
    re.compile(r"insert\s+(?:proof|argument|text)\s+here", re.IGNORECASE),
]
RESOLVED_CLAIM_STATUSES = {
    "proved",
    "verified_source",
    "exact_certificate",
    "derived_from_verified",
    "definition",
}
PROMOTION_DISPOSITIONS = {"solved", "promote_progress", "promote_negative_progress"}
ALL_DISPOSITIONS = PROMOTION_DISPOSITIONS | {"continue", "blocked"}
NEGATIVE_TYPES = {"obstruction", "counterexample", "classification"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--round-dir", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=240)
    return parser.parse_args()


def missing_placeholders(path: Path) -> list[str]:
    if not path.is_file():
        return ["<missing-file>"]
    text = path.read_text(encoding="utf-8", errors="replace")
    return sorted({match.group(0) for pattern in PLACEHOLDER_PATTERNS for match in pattern.finditer(text)})


def check_path(problem_dir: Path, value: str | None) -> Path | None:
    if not value:
        return None
    path = Path(value)
    if not path.is_absolute():
        path = problem_dir / path
    path = path.resolve()
    try:
        path.relative_to(problem_dir)
    except ValueError as exc:
        raise DiscoveryProofsError(f"artifact path escapes problem workspace: {path}") from exc
    return path


def compile_check(name: str, path: Path, timeout: int) -> dict[str, Any]:
    if not path.is_file():
        return {"name": name, "passed": False, "error": f"missing TeX file: {path}"}
    placeholders = missing_placeholders(path)
    if placeholders:
        return {
            "name": name,
            "passed": False,
            "error": "unresolved placeholders",
            "placeholders": placeholders,
            "path": str(path),
        }
    try:
        result = compile_tex_file(path, output_dir=path.parent, timeout=timeout)
    except DiscoveryProofsError as exc:
        return {"name": name, "passed": False, "error": str(exc), "path": str(path)}
    return {"name": name, **result}


def validate_diversity(
    problem_dir: Path,
    manifest: dict[str, Any],
    statement_registry: dict[str, Any],
    approach_registry: dict[str, Any],
    decisions: dict[str, Any],
) -> dict[str, Any]:
    number = int(manifest["round"])
    allocations = [a for a in manifest.get("allocations", []) if a.get("phase") == "discovery"]
    primary_family = manifest.get("primary_family_id")
    defined_variants = {
        item.get("variant_id") for item in manifest.get("internal_variants", []) if isinstance(item, dict)
    }
    used_variants = {a.get("variant_id") for a in allocations if a.get("variant_id")}
    errors: list[str] = []

    if manifest.get("round_granularity") != "one_primary_mechanism_with_internal_variants":
        errors.append("round does not certify one-primary-mechanism granularity")
    if len(defined_variants) < 2:
        errors.append("round has fewer than two registered internal variants")
    minimum_allocations = 2 if manifest.get("allocation_policy") == "adaptive-v1" else 4
    if len(allocations) < minimum_allocations:
        errors.append(f"at least {minimum_allocations} independent discovery allocations are required")
    if any(a.get("family_id") != primary_family for a in allocations):
        errors.append("discovery allocation escaped the round's primary mechanism family")
    if used_variants - defined_variants:
        errors.append(f"allocations use unregistered variants: {sorted(used_variants - defined_variants)}")
    if len(used_variants) < 2:
        errors.append("discovery work did not test at least two internal variants")
    if not manifest.get("blind_discovery"):
        errors.append("round manifest does not certify blind initial discovery")
    if manifest.get("favored_route_disclosed_to_independent_teams"):
        errors.append("favored route was disclosed during independent discovery")
    for allocation in allocations:
        if not allocation.get("blind_to_other_current_round_teams"):
            errors.append(f"initial discovery allocation {allocation.get('allocation_id')} is not blind")
        path = check_path(problem_dir, allocation.get("assignment_path"))
        if path is None or not path.exists():
            errors.append(
                f"assignment path for {allocation.get('allocation_id')} does not exist: {allocation.get('assignment_path')}"
            )
    paths = [a.get("assignment_path") for a in allocations]
    duplicates = sorted(path for path, count in Counter(paths).items() if path and count > 1)
    if duplicates:
        errors.append(f"parallel allocations share write paths: {duplicates}")
    roles = " ".join(str(a.get("role", "")).lower() for a in allocations)
    if manifest.get("allocation_policy") != "adaptive-v1" and "jester" not in roles:
        errors.append("discovery team lacks a chaotic-jester role")
    if not any(token in roles for token in ("counterexample", "obstruction", "adversarial")):
        errors.append("discovery team lacks a counterexample/obstruction role")
    if not any(token in roles for token in ("expert", "domain", "specialist")):
        errors.append("discovery team lacks a domain-expert role")

    exposure = manifest.get("literature_exposure_plan") or {}
    if not exposure.get("blind_teams") or not exposure.get("full_literature_teams") or not exposure.get("release_checkpoint"):
        errors.append("literature exposure plan does not preserve blind and source-informed tracks")

    proposal_registry = read_json(problem_dir / "portfolio" / "round_proposals.json", expected_type=dict)
    proposal = next(
        (item for item in proposal_registry.get("proposals", []) if item.get("proposal_id") == manifest.get("proposal_id")),
        None,
    )
    if proposal is None or proposal.get("status") != "launched" or proposal.get("launched_round") != number:
        errors.append("round is not bound to a launched reviewed proposal")
    elif proposal.get("proposal_sha256") != manifest.get("proposal_sha256"):
        errors.append("round proposal hash differs from its launch manifest")

    packets = read_json(
        problem_dir / "portfolio" / "cross_pollination_registry.json", expected_type=dict
    ).get("packets", [])
    relevant_packets = [
        item for item in packets if int(item.get("source_round", -1)) == number or int(item.get("target_round", -1)) == number
    ]
    for packet in relevant_packets:
        artifact = check_path(problem_dir, packet.get("artifact_path"))
        if artifact is None or not artifact.is_file() or sha256_file(artifact) != packet.get("artifact_sha256"):
            errors.append(f"cross-pollination packet {packet.get('packet_id')} artifact is missing or changed")
        if packet.get("status") == "evaluated" and not packet.get("evaluation"):
            errors.append(f"cross-pollination packet {packet.get('packet_id')} lacks its independent evaluation record")
    for object_type in manifest.get("cross_pollination_objects", []):
        if not any(item.get("object_type") == object_type and item.get("status") == "evaluated" for item in relevant_packets):
            errors.append(f"declared cross-pollination object type {object_type} lacks an independent evaluation")

    family_entries = approach_registry.get("families", [])
    for family in family_entries:
        if family.get("status") in {"blocked", "blocked_equivalent_strength"}:
            blocker = family.get("blocker") or {}
            for key in ("blocking_lemma", "strength_relation_to_target", "reason", "round"):
                if not blocker.get(key):
                    errors.append(f"blocked family {family.get('family_id')} lacks blocker field {key}")
            if not family.get("new_mechanism_required"):
                errors.append(f"blocked family {family.get('family_id')} is not marked new_mechanism_required")
        for reopen in family.get("reopen_history", []):
            if len(str(reopen.get("new_mechanism", "")).strip()) < 20:
                errors.append(f"family {family.get('family_id')} has a vague reopening mechanism")
            if len(set(reopen.get("endorsed_by", []))) < 2:
                errors.append(f"family {family.get('family_id')} was reopened without two endorsers")

    return {
        "passed": not errors,
        "errors": errors,
        "discovery_allocations": len(allocations),
        "primary_family_id": primary_family,
        "defined_variants": sorted(defined_variants),
        "used_variants": sorted(used_variants),
        "evaluated_cross_pollination_packets": len([item for item in relevant_packets if item.get("status") == "evaluated"]),
    }


def validate_triage(round_dir: Path, accepted_ids: list[str]) -> dict[str, Any]:
    path = round_dir / "02-conjecture" / "triage_matrix.json"
    errors: list[str] = []
    try:
        data = read_json(path, expected_type=dict)
    except DiscoveryProofsError as exc:
        return {"passed": False, "errors": [str(exc)]}
    entries = data.get("entries", [])
    by_id = {entry.get("statement_id"): entry for entry in entries}
    for statement_id in accepted_ids:
        entry = by_id.get(statement_id)
        if entry is None:
            errors.append(f"accepted statement {statement_id} has no triage entry")
            continue
        if len(set(entry.get("evaluators", []))) < 2:
            errors.append(f"statement {statement_id} lacks two independent conjecture evaluators")
        if entry.get("decision") not in {"selected_for_proof", "proof_in_progress", "verified"}:
            errors.append(f"statement {statement_id} was not selected through conjecture triage")
        for field in ("well_formed", "noncircular", "target_relevance_checked", "counterexample_pressure_applied"):
            if entry.get(field) is not True:
                errors.append(f"triage for {statement_id} does not certify {field}")
    return {"passed": not errors, "errors": errors, "entry_count": len(entries)}


def validate_claim_ledger(
    path: Path,
    proof_hash: str,
    canonical_author: str,
) -> dict[str, Any]:
    errors: list[str] = []
    try:
        ledger = read_json(path, expected_type=dict)
    except DiscoveryProofsError as exc:
        return {"passed": False, "errors": [str(exc)]}
    if ledger.get("canonical_proof_hash") != proof_hash:
        errors.append("claim ledger is bound to a different proof hash")
    claims = ledger.get("claims", [])
    if not claims:
        errors.append("claim ledger is empty")
    ids = [claim.get("claim_id") for claim in claims]
    duplicate_ids = sorted(value for value, count in Counter(ids).items() if value and count > 1)
    if duplicate_ids:
        errors.append(f"duplicate claim IDs: {duplicate_ids}")
    for claim in claims:
        if not claim.get("statement"):
            errors.append(f"claim {claim.get('claim_id')} lacks an exact statement")
        if claim.get("essential") and claim.get("status") not in RESOLVED_CLAIM_STATUSES:
            errors.append(
                f"essential claim {claim.get('claim_id')} remains in status {claim.get('status')}"
            )
        if claim.get("essential"):
            check = claim.get("independent_check") or {}
            if check.get("status") not in {"accept", "verified", "passed"}:
                errors.append(f"essential claim {claim.get('claim_id')} lacks an accepting independent check")
            if not check.get("agent"):
                errors.append(f"essential claim {claim.get('claim_id')} lacks an independent checker")
            if check.get("agent") == canonical_author:
                errors.append(f"canonical author self-checked essential claim {claim.get('claim_id')}")
    return {"passed": not errors, "errors": errors, "claim_count": len(claims)}


def validate_source_scope(
    problem_dir: Path,
    path: Path,
    proof_text: str,
    proof_hash: str,
    expected_hashes: dict[str, str],
) -> dict[str, Any]:
    errors: list[str] = []
    try:
        scope = read_json(path, expected_type=dict)
    except DiscoveryProofsError as exc:
        return {"passed": False, "errors": [str(exc)]}
    if scope.get("canonical_proof_hash") != proof_hash:
        errors.append("source-scope map is bound to a different proof hash")
    entries = scope.get("entries", [])
    has_citations = "\\cite" in proof_text
    if has_citations and not scope.get("uses_external_sources"):
        errors.append("proof contains citations but source scope declares no external sources")
    if scope.get("uses_external_sources") and not entries:
        errors.append("source scope declares external sources but has no entries")
    actual_hashes: dict[str, str] = {}
    for index, entry in enumerate(entries, 1):
        label = entry.get("source_id") or f"entry-{index}"
        source = check_path(problem_dir, entry.get("source_path"))
        if source is None or not source.is_file():
            errors.append(f"source-scope {label} has a missing source file")
            continue
        digest = sha256_file(source)
        relative = relative_posix(source, problem_dir)
        actual_hashes[relative] = digest
        if entry.get("source_sha256") != digest:
            errors.append(f"source-scope hash mismatch for {label}")
        if entry.get("load_bearing"):
            for field in (
                "source_location",
                "source_hypotheses",
                "source_conclusion",
                "manuscript_claim_ids",
                "hypothesis_match",
                "auditor",
            ):
                if not entry.get(field):
                    errors.append(f"load-bearing source {label} lacks {field}")
            if entry.get("status") != "verified":
                errors.append(f"load-bearing source {label} is not verified")
    if actual_hashes != expected_hashes:
        errors.append("canonical metadata source hashes do not equal the audited source-scope hashes")
    return {
        "passed": not errors,
        "errors": errors,
        "entry_count": len(entries),
        "actual_source_hashes": actual_hashes,
    }


def critic_modes(teams: list[Any]) -> set[str]:
    modes: set[str] = set()
    for team in teams:
        if isinstance(team, dict):
            modes.add(str(team.get("mode", "")))
        else:
            modes.add(str(team))
    return modes


def validate_one_statement(
    problem_dir: Path,
    round_dir: Path,
    statement: dict[str, Any],
    timeout: int,
) -> dict[str, Any]:
    statement_id = statement["statement_id"]
    errors: list[str] = []
    proof_dir = round_dir / "03-proof" / "statements" / statement_id / "canonical"
    critic_dir = round_dir / "04-critique" / "statements" / statement_id
    required = [
        proof_dir / "proof.tex",
        proof_dir / "references.bib",
        proof_dir / "claim_ledger.json",
        proof_dir / "source_scope.json",
        proof_dir / "canonical.json",
        critic_dir / "critic_report.tex",
        critic_dir / "verdict.json",
        critic_dir / "fresh" / "fresh_report.tex",
    ]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        return {"statement_id": statement_id, "passed": False, "errors": [f"missing files: {missing}"]}

    proof_path = proof_dir / "proof.tex"
    proof_text = proof_path.read_text(encoding="utf-8", errors="replace")
    proof_hash = sha256_file(proof_path)
    metadata = read_json(proof_dir / "canonical.json", expected_type=dict)
    audited_payload = b""
    try:
        audited_payload = extract_audited_payload(proof_path, statement_id)
    except DiscoveryProofsError as exc:
        errors.append(str(exc))
    audited_payload_hash = sha256_bytes(audited_payload) if audited_payload else None
    if not metadata.get("frozen"):
        errors.append("canonical proof is not frozen")
    if metadata.get("proof_sha256") != proof_hash:
        errors.append("canonical metadata proof hash mismatch")
    if metadata.get("audited_payload_sha256") != audited_payload_hash:
        errors.append("canonical metadata audited-payload hash mismatch")
    if metadata.get("audited_payload_bytes") != len(audited_payload):
        errors.append("canonical metadata audited-payload byte count mismatch")
    if statement.get("canonical_hash") != proof_hash:
        errors.append("statement registry canonical hash mismatch")
    if metadata.get("registered_statement_sha256") != statement.get("exact_statement_sha256"):
        errors.append("registered statement hash changed after proof capsule creation")
    if sha256_text(statement.get("exact_statement_tex", "")) != statement.get("exact_statement_sha256"):
        errors.append("statement registry exact-statement hash is internally inconsistent")
    payload_text = audited_payload.decode("utf-8", errors="replace")
    if statement.get("exact_statement_tex", "") not in payload_text:
        note = metadata.get("statement_rendering_equivalence_note")
        if not note:
            errors.append("audited proof payload does not contain the registered exact statement and gives no equivalence note")
    if metadata.get("references_sha256") != sha256_file(proof_dir / "references.bib"):
        errors.append("canonical bibliography hash mismatch")
    snapshot = check_path(problem_dir, metadata.get("snapshot_path"))
    if snapshot is None or not snapshot.is_file() or sha256_file(snapshot) != proof_hash:
        errors.append("frozen proof snapshot is missing or differs from proof.tex")
    canonical_author = str(metadata.get("canonical_author") or "")
    if not canonical_author:
        errors.append("canonical author is not recorded")
    if len(set(metadata.get("author_teams", []))) < 2:
        errors.append("fewer than two independent author teams are recorded")

    proof_placeholders = missing_placeholders(proof_path)
    if proof_placeholders:
        errors.append(f"proof contains unresolved placeholders: {proof_placeholders}")
    proof_compile = compile_check(f"{statement_id}-proof", proof_path, timeout)
    if not proof_compile.get("passed"):
        errors.append("proof TeX failed compilation")

    claim_check = validate_claim_ledger(proof_dir / "claim_ledger.json", proof_hash, canonical_author)
    errors.extend(claim_check.get("errors", []))
    source_check = validate_source_scope(
        problem_dir,
        proof_dir / "source_scope.json",
        proof_text,
        proof_hash,
        metadata.get("source_hashes", {}),
    )
    errors.extend(source_check.get("errors", []))

    verdict = read_json(critic_dir / "verdict.json", expected_type=dict)
    if verdict.get("canonical_proof_hash") != proof_hash:
        errors.append("critic verdict is bound to a different proof hash")
    if verdict.get("consensus") != "accept":
        errors.append("critic consensus does not accept")
    if verdict.get("fresh_critic") != "accept":
        errors.append("fresh critic does not accept")
    if verdict.get("fresh_critic_independent") is not True:
        errors.append("fresh critic independence is not certified")
    fresh_agent = verdict.get("fresh_critic_agent")
    if not fresh_agent:
        errors.append("fresh critic agent is not recorded")
    if fresh_agent == canonical_author:
        errors.append("canonical author also served as fresh critic")
    if fresh_agent in set(verdict.get("author_agents", [])):
        errors.append("fresh critic appears in the author-agent list")
    if verdict.get("fatal_findings_open"):
        errors.append("fatal critic findings remain open")
    if verdict.get("major_findings_open"):
        errors.append("major critic findings remain open")
    if verdict.get("source_scope_passed") is not True:
        errors.append("verdict does not pass source scope")
    if verdict.get("formal_requirements_passed") is not True:
        errors.append("verdict does not pass formal requirements")
    if verdict.get("source_hashes", {}) != metadata.get("source_hashes", {}):
        errors.append("verdict source hashes differ from canonical metadata")
    teams = verdict.get("critic_teams", [])
    if len(teams) < 2:
        errors.append("fewer than two critic teams are recorded")
    modes = critic_modes(teams)
    if "continuity" not in modes:
        errors.append("no continuity critic team is recorded")
    if not modes.intersection({"fresh", "independent", "blind"}):
        errors.append("no independent critic team is recorded")

    critic_text = (critic_dir / "critic_report.tex").read_text(encoding="utf-8", errors="replace")
    fresh_text = (critic_dir / "fresh" / "fresh_report.tex").read_text(encoding="utf-8", errors="replace")
    if proof_hash not in critic_text:
        errors.append("critic report does not display the canonical proof hash")
    if proof_hash not in fresh_text:
        errors.append("fresh report does not display the canonical proof hash")
    critic_compile = compile_check(f"{statement_id}-critic", critic_dir / "critic_report.tex", timeout)
    fresh_compile = compile_check(f"{statement_id}-fresh", critic_dir / "fresh" / "fresh_report.tex", timeout)
    if not critic_compile.get("passed"):
        errors.append("critic report failed compilation")
    if not fresh_compile.get("passed"):
        errors.append("fresh critic report failed compilation")

    formal_check = None
    if metadata.get("formal_required"):
        formal_check = validate_formal_binding(
            problem_dir, metadata.get("formal_summary_path"), statement_id,
            proof_hash, canonical_author,
        )
        errors.extend(formal_check["errors"])

    if statement.get("status") not in {"verified", "conditional"}:
        errors.append(f"statement registry status is not promotable: {statement.get('status')}")

    return {
        "statement_id": statement_id,
        "passed": not errors,
        "errors": errors,
        "canonical_proof_hash": proof_hash,
        "audited_payload_sha256": audited_payload_hash,
        "audited_payload_bytes": len(audited_payload),
        "proof_compile": proof_compile,
        "critic_compile": critic_compile,
        "fresh_compile": fresh_compile,
        "claim_ledger": claim_check,
        "source_scope": source_check,
        "formal_binding": formal_check,
        "metadata_path": relative_posix(proof_dir / "canonical.json", problem_dir),
        "proof_path": relative_posix(proof_path, problem_dir),
        "critic_report_path": relative_posix(critic_dir / "critic_report.tex", problem_dir),
        "fresh_report_path": relative_posix(critic_dir / "fresh" / "fresh_report.tex", problem_dir),
        "verdict_path": relative_posix(critic_dir / "verdict.json", problem_dir),
    }


def main() -> int:
    args = parse_args()
    round_dir = args.round_dir.resolve()
    gate_dir = round_dir / "gate"
    gate_dir.mkdir(parents=True, exist_ok=True)
    checks: dict[str, Any] = {}
    errors: list[str] = []
    try:
        problem_dir = problem_dir_from_round(round_dir)
        state = read_json(problem_dir / "state.json", expected_type=dict)
        manifest = read_json(round_dir / "round_manifest.json", expected_type=dict)
        decisions = read_json(round_dir / "05-synthesis" / "decisions.json", expected_type=dict)
        approach_registry = read_json(problem_dir / "portfolio" / "approach_registry.json", expected_type=dict)
        statement_registry = read_json(problem_dir / "portfolio" / "statement_registry.json", expected_type=dict)

        orchestrator = manifest.get("orchestrator") or {}
        orchestration_errors: list[str] = []
        if not orchestrator.get("name"):
            orchestration_errors.append("round has no dedicated orchestrator name")
        if not orchestrator.get("field_match"):
            orchestration_errors.append("round orchestrator has no mathematical field match")
        for field in ("round_remit", "resource_envelope", "grace_period"):
            if len(str(manifest.get(field, "")).strip()) < 8:
                orchestration_errors.append(f"round manifest lacks a concrete {field}")
        checks["round_orchestration"] = {
            "passed": not orchestration_errors,
            "errors": orchestration_errors,
            "orchestrator": orchestrator,
        }
        errors.extend(orchestration_errors)

        milestone_reviews = manifest.get("milestone_reviews", [])
        milestone_errors: list[str] = []
        if not milestone_reviews:
            milestone_errors.append("successful round lacks an event-triggered mathematical milestone review")
        else:
            latest_review = milestone_reviews[-1]
            review_path = check_path(problem_dir, latest_review.get("path"))
            if review_path is None or not review_path.is_file() or sha256_file(review_path) != latest_review.get("sha256"):
                milestone_errors.append("latest milestone review is missing or changed")
            if latest_review.get("decision") == "close" or latest_review.get("resource_action") == "terminate":
                milestone_errors.append("a round marked for termination may not pass as successful")
        checks["mathematical_milestones"] = {"passed": not milestone_errors, "errors": milestone_errors}
        errors.extend(milestone_errors)

        disposition = decisions.get("disposition")
        if disposition not in ALL_DISPOSITIONS:
            errors.append(f"invalid synthesis disposition: {disposition}")
        accepted_ids = list(dict.fromkeys(decisions.get("accepted_statement_ids", [])))
        if disposition in PROMOTION_DISPOSITIONS and not accepted_ids:
            errors.append("promotion disposition requires at least one accepted statement")
        if disposition not in PROMOTION_DISPOSITIONS and accepted_ids:
            errors.append("continue/blocked disposition may not list accepted statements for promotion")
        if disposition == "solved" and decisions.get("target_solved") is not True:
            errors.append("solved disposition requires target_solved=true")
        if disposition != "solved" and decisions.get("target_solved") is True:
            errors.append("target_solved=true is allowed only with solved disposition")

        phase_required = [
            round_dir / "00-literature" / "literature_report.md",
            round_dir / "01-discovery" / "01-free-exploration" / "free_exploration.md",
            round_dir / "01-discovery" / "02-mechanism-extraction" / "mechanism_dossier.json",
            round_dir / "01-discovery" / "03-statement-crystallization" / "candidate_statements.json",
            round_dir / "01-discovery" / "03-statement-crystallization" / "discovery_report.tex",
            round_dir / "02-conjecture" / "triage_matrix.json",
            round_dir / "02-conjecture" / "conjecture_report.tex",
            round_dir / "05-synthesis" / "synthesis_report.tex",
            round_dir / "05-synthesis" / "portfolio_updates.json",
            round_dir / "05-synthesis" / "next_round_brief.md",
        ]
        missing = [str(path) for path in phase_required if not path.is_file()]
        checks["required_phase_artifacts"] = {"passed": not missing, "missing": missing}
        errors.extend(f"missing phase artifact: {path}" for path in missing)

        dossier_errors: list[str] = []
        dossier_path = round_dir / "01-discovery" / "02-mechanism-extraction" / "mechanism_dossier.json"
        if dossier_path.is_file():
            dossier = read_json(dossier_path, expected_type=dict)
            if dossier.get("primary_family_id") != manifest.get("primary_family_id"):
                dossier_errors.append("mechanism dossier is not bound to the primary family")
            if len(str(dossier.get("extracted_mechanism", "")).strip()) < 20:
                dossier_errors.append("mechanism dossier lacks a concrete extracted mechanism")
            if not dossier.get("variant_findings"):
                dossier_errors.append("mechanism dossier lacks variant findings")
            if not dossier.get("failed_ideas"):
                dossier_errors.append("mechanism dossier must retain failed ideas or explicitly justify none")
            if not dossier.get("objects_for_transfer"):
                dossier_errors.append("mechanism dossier lacks typed objects for cross-pollination")
        checks["staged_discovery"] = {
            "passed": not dossier_errors and dossier_path.is_file(),
            "errors": dossier_errors,
        }
        errors.extend(dossier_errors)

        phase_status = manifest.get("phase_status", {})
        incomplete = [phase for phase, status in phase_status.items() if status != "complete"]
        checks["phase_status"] = {"passed": not incomplete, "incomplete": incomplete}
        if incomplete:
            errors.append(f"round phases not marked complete: {incomplete}")

        report_checks = []
        for label, path in (
            ("discovery-report", round_dir / "01-discovery" / "03-statement-crystallization" / "discovery_report.tex"),
            ("conjecture-report", round_dir / "02-conjecture" / "conjecture_report.tex"),
            ("synthesis-report", round_dir / "05-synthesis" / "synthesis_report.tex"),
        ):
            report = compile_check(label, path, args.timeout)
            report_checks.append(report)
            if not report.get("passed"):
                errors.append(f"{label} failed strict placeholder/compilation check")
        checks["phase_reports"] = {"passed": all(r.get("passed") for r in report_checks), "reports": report_checks}

        diversity = validate_diversity(
            problem_dir, manifest, statement_registry, approach_registry, decisions
        )
        checks["portfolio_diversity"] = diversity
        errors.extend(diversity.get("errors", []))

        triage = validate_triage(round_dir, accepted_ids)
        checks["conjecture_triage"] = triage
        errors.extend(triage.get("errors", []))

        statements_by_id = {entry.get("statement_id"): entry for entry in statement_registry.get("statements", [])}
        unknown = sorted(set(accepted_ids) - statements_by_id.keys())
        if unknown:
            errors.append(f"accepted statement IDs are unknown: {unknown}")
        if disposition == "promote_negative_progress":
            wrong_types = [
                statement_id
                for statement_id in accepted_ids
                if statements_by_id.get(statement_id, {}).get("type") not in NEGATIVE_TYPES
            ]
            if wrong_types:
                errors.append(
                    "promote_negative_progress accepts only verified obstruction, counterexample, or classification statements: "
                    + str(wrong_types)
                )
        statement_results: list[dict[str, Any]] = []
        for statement_id in accepted_ids:
            if statement_id in statements_by_id:
                result = validate_one_statement(
                    problem_dir, round_dir, statements_by_id[statement_id], args.timeout
                )
                statement_results.append(result)
                errors.extend(result.get("errors", []))
        checks["accepted_statements"] = {
            "passed": all(result.get("passed") for result in statement_results) and not unknown,
            "results": statement_results,
        }

        root_evaluation_errors = (
            validate_root_evaluation(state, decisions)
            if disposition in PROMOTION_DISPOSITIONS
            else []
        )
        checks["root_evaluation"] = {
            "passed": not root_evaluation_errors,
            "errors": root_evaluation_errors,
            "evaluation": decisions.get("root_evaluation"),
        }
        errors.extend(root_evaluation_errors)

        synthesis_path = round_dir / "05-synthesis" / "synthesis_report.tex"
        synthesis_text = (
            synthesis_path.read_text(encoding="utf-8", errors="replace")
            if synthesis_path.is_file()
            else ""
        )
        synthesis_bytes = synthesis_path.read_bytes() if synthesis_path.is_file() else b""
        synthesis_binding_errors: list[str] = []
        proof_coverage_entries: list[dict[str, Any]] = []
        for result in statement_results:
            statement_id = str(result.get("statement_id"))
            proof_hash = str(result.get("canonical_proof_hash"))
            exact_statement = str(statements_by_id.get(statement_id, {}).get("exact_statement_tex", ""))
            exact_statement_hash = str(
                statements_by_id.get(statement_id, {}).get("exact_statement_sha256", "")
            )
            exact_statement_occurrences = (
                synthesis_text.count(exact_statement) if exact_statement else 0
            )
            if statement_id not in synthesis_text:
                synthesis_binding_errors.append(
                    f"round synthesis does not identify accepted statement {statement_id}"
                )
            if proof_hash not in synthesis_text:
                synthesis_binding_errors.append(
                    f"round synthesis is not bound to canonical proof hash for {statement_id}"
                )
            if exact_statement and exact_statement not in synthesis_text:
                synthesis_binding_errors.append(
                    f"round synthesis does not contain the exact registered statement {statement_id}"
                )
            proof_path = problem_dir / str(result.get("proof_path", ""))
            try:
                payload = extract_audited_payload(proof_path, statement_id)
            except DiscoveryProofsError as exc:
                synthesis_binding_errors.append(str(exc))
                payload = b""
            payload_hash = sha256_bytes(payload) if payload else None
            occurrences = synthesis_bytes.count(payload) if payload else 0
            if occurrences != 1:
                synthesis_binding_errors.append(
                    f"round synthesis must embed exactly one byte-identical complete audited payload for {statement_id}; found {occurrences}"
                )
            proof_coverage_entries.append(
                {
                    "statement_id": statement_id,
                    "canonical_proof_path": str(result.get("proof_path")),
                    "canonical_proof_sha256": proof_hash,
                    "audited_payload_sha256": payload_hash,
                    "audited_payload_bytes": len(payload),
                    "exact_statement_sha256": exact_statement_hash,
                    "exact_statement_occurrences": exact_statement_occurrences,
                    "precise_statement_included": exact_statement_occurrences >= 1,
                    "inclusion_mode": "embedded_exact_bytes",
                    "occurrences": occurrences,
                }
            )
        proof_coverage = {
            "schema_version": 1,
            "scope": "round",
            "round": int(manifest.get("round")),
            "synthesis_path": relative_posix(synthesis_path, problem_dir),
            "synthesis_sha256": sha256_file(synthesis_path) if synthesis_path.is_file() else None,
            "complete_proof_requirement": "exact marker-delimited audited payload",
            "entries": proof_coverage_entries,
            "passed": not synthesis_binding_errors,
            "errors": synthesis_binding_errors,
        }
        proof_coverage_path = gate_dir / "proof_coverage.json"
        write_json(proof_coverage_path, proof_coverage)
        checks["round_synthesis_binding"] = {
            "passed": not synthesis_binding_errors,
            "errors": synthesis_binding_errors,
            "path": relative_posix(synthesis_path, problem_dir),
            "proof_coverage_manifest": relative_posix(proof_coverage_path, problem_dir),
            "proof_coverage_manifest_sha256": sha256_file(proof_coverage_path),
        }
        errors.extend(synthesis_binding_errors)

        if disposition == "solved":
            solution_id = decisions.get("solution_statement_id")
            solution = statements_by_id.get(solution_id)
            if solution_id not in accepted_ids:
                errors.append("solution_statement_id is not among accepted statements")
            elif not solution or solution.get("type") != "target":
                errors.append("solution_statement_id does not identify a target statement")
            elif solution.get("status") != "verified":
                errors.append("target solution must be verified, not merely conditional")

        passed = not errors
        promotion_allowed = passed and disposition in PROMOTION_DISPOSITIONS
        gate = {
            "schema_version": 1,
            "mode": "strict",
            "problem_id": state.get("problem_id"),
            "round": manifest.get("round"),
            "disposition": disposition,
            "passed": passed,
            "promotion_allowed": promotion_allowed,
            "accepted_statement_ids": accepted_ids,
            "target_solved": bool(decisions.get("target_solved")),
            "synthesis_tex_sha256": sha256_file(synthesis_path),
            "proof_coverage_manifest": relative_posix(proof_coverage_path, problem_dir),
            "proof_coverage_manifest_sha256": sha256_file(proof_coverage_path),
            "checks": checks,
            "errors": errors,
            "validated_at": utc_now(),
        }
        write_json(gate_dir / "gate.json", gate)
        print(json.dumps(gate, indent=2, ensure_ascii=False))
        return 0 if passed else 1
    except DiscoveryProofsError as exc:
        gate = {
            "schema_version": 1,
            "mode": "strict",
            "passed": False,
            "promotion_allowed": False,
            "errors": [str(exc)],
            "validated_at": utc_now(),
        }
        write_json(gate_dir / "gate.json", gate)
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
