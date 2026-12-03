#!/usr/bin/env python3
"""Apply an independent, hash-bound, deterministic gate to the root synthesis."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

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

RESOLVED = {"proved", "verified_source", "derived_from_verified", "definition", "exact_certificate"}
PLACEHOLDERS = [re.compile(r"@@[A-Z0-9_]+@@"), re.compile(r"\b(?:TODO|TBD|FIXME)\b", re.IGNORECASE)]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem-dir", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=240)
    return parser.parse_args()


def report_check(path: Path, digest: str, timeout: int) -> dict[str, Any]:
    if not path.is_file():
        return {"passed": False, "error": f"missing report: {path}"}
    text = path.read_text(encoding="utf-8", errors="replace")
    if digest not in text:
        return {"passed": False, "error": "report does not name the canonical synthesis hash"}
    markers = sorted({m.group(0) for pattern in PLACEHOLDERS for m in pattern.finditer(text)})
    if markers:
        return {"passed": False, "error": "report contains unresolved placeholders", "placeholders": markers}
    result = compile_tex_file(path, output_dir=path.parent, timeout=timeout)
    return {"passed": bool(result.get("passed")), **result}


def main() -> int:
    args = parse_args()
    problem_dir = args.problem_dir.resolve()
    gate_path = problem_dir / "programme-synthesis" / "gate" / "gate.json"
    errors: list[str] = []
    checks: dict[str, Any] = {}
    try:
        state = read_json(problem_dir / "state.json", expected_type=dict)
        if state.get("active_rounds"):
            errors.append("active rounds remain open")
        root = problem_dir / "programme-synthesis"
        canonical = root / "canonical"
        tex_path = canonical / "synthesis.tex"
        metadata = read_json(canonical / "canonical.json", expected_type=dict)
        root_inputs = verify_root_input_manifest(problem_dir)
        root_manifest = root_inputs["manifest"]
        digest = sha256_file(tex_path)
        if not metadata.get("frozen") or metadata.get("synthesis_sha256") != digest:
            errors.append("programme synthesis is not the frozen canonical hash")
        snapshot_path = problem_dir / str(metadata.get("snapshot_path", ""))
        if not snapshot_path.is_file() or sha256_file(snapshot_path) != digest:
            errors.append("canonical programme synthesis snapshot is missing or inconsistent")
        text = tex_path.read_text(encoding="utf-8", errors="replace")
        markers = sorted({m.group(0) for pattern in PLACEHOLDERS for m in pattern.finditer(text)})
        if markers:
            errors.append(f"programme synthesis contains placeholders: {markers}")
        if metadata.get("root_input_manifest_sha256") != root_inputs["sha256"]:
            errors.append("programme synthesis is frozen against a stale root-input manifest")
        if metadata.get("root_input_set_sha256") != root_inputs["input_set_sha256"]:
            errors.append("programme synthesis is frozen against a stale root-input set")
        expected_input_hashes: dict[str, str] = {}
        for entry in root_manifest.get("round_syntheses", []):
            expected_input_hashes[entry["tex"]] = entry["tex_sha256"]
            expected_input_hashes[entry["proof_coverage"]] = entry[
                "proof_coverage_sha256"
            ]
        for entry in root_manifest.get("accepted_proofs", []):
            expected_input_hashes[entry["proof_tex"]] = entry[
                "canonical_tex_sha256"
            ]
        evaluations = root_manifest["round_evaluations"]
        expected_input_hashes[evaluations["json_path"]] = evaluations["json_sha256"]
        expected_input_hashes[evaluations["markdown_path"]] = evaluations[
            "markdown_sha256"
        ]
        expected_input_hashes[root_manifest["original_problem"]["path"]] = root_manifest[
            "original_problem"
        ]["sha256"]
        expected_input_hashes[root_manifest["current_goal"]["path"]] = root_manifest[
            "current_goal"
        ]["sha256"]
        expected_input_hashes[root_inputs["path"]] = root_inputs["sha256"]
        if metadata.get("input_hashes", {}) != expected_input_hashes:
            errors.append("programme input hashes do not exactly equal the maintained root inputs")
        compile_result = compile_tex_file(tex_path, output_dir=canonical, timeout=args.timeout)
        checks["synthesis_compile"] = compile_result
        if not compile_result.get("passed"):
            errors.append("programme synthesis compilation failed")
        for rel, expected in metadata.get("input_hashes", {}).items():
            path = problem_dir / rel
            if not path.is_file() or sha256_file(path) != expected:
                errors.append(f"programme synthesis input changed: {rel}")
            if expected not in text:
                errors.append(f"programme synthesis omits bound input hash: {rel}")

        proof_coverage_path = canonical / "proof_coverage.json"
        proof_coverage = read_json(proof_coverage_path, expected_type=dict)
        if sha256_file(proof_coverage_path) != metadata.get(
            "proof_coverage_manifest_sha256"
        ):
            errors.append("programme proof-coverage manifest hash mismatch")
        coverage_entries: list[dict[str, Any]] = []
        synthesis_bytes = tex_path.read_bytes()
        for entry in root_manifest.get("accepted_proofs", []):
            proof_path = problem_dir / entry["proof_tex"]
            payload = extract_audited_payload(proof_path, entry["statement_id"])
            payload_hash = sha256_bytes(payload)
            occurrences = synthesis_bytes.count(payload)
            exact_statement = str(entry.get("exact_statement_tex", ""))
            exact_statement_hash = str(entry.get("exact_statement_sha256", ""))
            exact_statement_occurrences = text.count(exact_statement) if exact_statement else 0
            coverage_entries.append(
                {
                    "statement_id": entry["statement_id"],
                    "canonical_proof_path": entry["proof_tex"],
                    "canonical_proof_sha256": entry["canonical_tex_sha256"],
                    "audited_payload_sha256": payload_hash,
                    "audited_payload_bytes": len(payload),
                    "exact_statement_sha256": exact_statement_hash,
                    "exact_statement_occurrences": exact_statement_occurrences,
                    "precise_statement_included": exact_statement_occurrences >= 1,
                    "inclusion_mode": "embedded_exact_bytes",
                    "occurrences": occurrences,
                }
            )
            if payload_hash != entry.get("audited_payload_sha256"):
                errors.append(
                    f"accepted proof payload hash changed for {entry['statement_id']}"
                )
            if not exact_statement or sha256_text(exact_statement) != exact_statement_hash:
                errors.append(
                    f"root input exact-statement hash changed for {entry['statement_id']}"
                )
            if exact_statement_occurrences < 1:
                errors.append(
                    f"programme synthesis omits exact registered statement {entry['statement_id']}"
                )
            if occurrences != 1:
                errors.append(
                    "programme synthesis must embed exactly one complete audited payload for "
                    f"{entry['statement_id']}; found {occurrences}"
                )
        if proof_coverage.get("scope") != "programme":
            errors.append("programme proof-coverage manifest has the wrong scope")
        if proof_coverage.get("synthesis_sha256") != digest:
            errors.append("programme proof-coverage manifest names a different synthesis hash")
        if proof_coverage.get("root_input_manifest_sha256") != root_inputs["sha256"]:
            errors.append("programme proof coverage names a stale root-input manifest")
        if proof_coverage.get("root_input_set_sha256") != root_inputs["input_set_sha256"]:
            errors.append("programme proof coverage names a stale root-input set")
        if proof_coverage.get("entries") != coverage_entries or proof_coverage.get("passed") is not True:
            errors.append("programme proof-coverage entries do not exactly match accepted proofs")
        checks["proof_coverage"] = {
            "passed": not any("proof" in item and "coverage" in item for item in errors)
            and all(
                item["occurrences"] == 1
                and item["precise_statement_included"] is True
                for item in coverage_entries
            ),
            "manifest": relative_posix(proof_coverage_path, problem_dir),
            "manifest_sha256": sha256_file(proof_coverage_path),
            "entries": coverage_entries,
        }
        checks["root_inputs"] = {
            "passed": metadata.get("root_input_manifest_sha256") == root_inputs["sha256"]
            and metadata.get("root_input_set_sha256") == root_inputs["input_set_sha256"]
            and metadata.get("input_hashes", {}) == expected_input_hashes,
            "manifest": root_inputs["path"],
            "manifest_sha256": root_inputs["sha256"],
            "input_set_sha256": root_inputs["input_set_sha256"],
        }

        scope = read_json(canonical / "source_scope.json", expected_type=dict)
        if scope.get("canonical_synthesis_hash") != digest:
            errors.append("programme source scope is bound to a different synthesis hash")
        scoped_inputs = {
            str(item.get("path")): str(item.get("sha256"))
            for item in scope.get("entries", [])
            if item.get("load_bearing") is True
        }
        if scoped_inputs != metadata.get("input_hashes", {}):
            errors.append("programme source scope does not exactly cover the promoted input hashes")

        ledger = read_json(canonical / "claim_ledger.json", expected_type=dict)
        if ledger.get("canonical_synthesis_hash") != digest:
            errors.append("programme claim ledger is bound to a different synthesis hash")
        claims = ledger.get("claims", [])
        if not claims:
            errors.append("programme claim ledger is empty")
        author = metadata.get("canonical_author")
        for index, claim in enumerate(claims, start=1):
            if claim.get("status") not in RESOLVED:
                errors.append(f"programme claim {index} is unresolved")
            evidence = problem_dir / str(claim.get("evidence_path", ""))
            try:
                evidence.resolve().relative_to(problem_dir)
            except ValueError:
                errors.append(f"programme claim {index} evidence escapes the problem workspace")
            if not evidence.is_file():
                errors.append(f"programme claim {index} lacks archived evidence")
            reviewers = set(claim.get("reviewed_by", []))
            if not reviewers or reviewers == {author}:
                errors.append(f"programme claim {index} lacks independent review")
        checks["claim_ledger"] = {"passed": not any("programme claim" in item for item in errors), "claim_count": len(claims)}

        verdict = read_json(root / "critique" / "verdict.json", expected_type=dict)
        if verdict.get("canonical_synthesis_hash") != digest:
            errors.append("programme critic verdict names a different canonical hash")
        if verdict.get("canonical_author") != metadata.get("canonical_author"):
            errors.append("programme verdict canonical author differs from frozen metadata")
        if set(verdict.get("author_teams", [])) != set(metadata.get("author_teams", [])):
            errors.append("programme verdict author teams differ from frozen metadata")
        if verdict.get("consensus") != "accept" or verdict.get("fresh_critic") != "accept":
            errors.append("programme synthesis lacks consensus and fresh-critic acceptance")
        teams = list(dict.fromkeys(verdict.get("critic_teams", [])))
        if len(teams) < 2:
            errors.append("programme synthesis lacks two independent critic teams")
        fresh_agent = verdict.get("fresh_critic_agent")
        if not verdict.get("fresh_critic_independent") or not fresh_agent or fresh_agent == author or fresh_agent in teams:
            errors.append("programme fresh critic is not independent")
        if verdict.get("fatal_findings_open") or verdict.get("major_findings_open"):
            errors.append("programme synthesis has open fatal or major findings")
        if verdict.get("source_scope_passed") is not True or verdict.get("claim_ledger_passed") is not True:
            errors.append("programme source-scope or claim-ledger audit did not pass")
        if verdict.get("input_hashes") != metadata.get("input_hashes"):
            errors.append("programme verdict input hashes differ from the canonical metadata")
        critic = report_check(root / "critique" / "critic_report.tex", digest, args.timeout)
        fresh = report_check(root / "critique" / "fresh" / "fresh_report.tex", digest, args.timeout)
        checks["critic_report"] = critic
        checks["fresh_report"] = fresh
        if not critic.get("passed") or not fresh.get("passed"):
            errors.append("programme critic or fresh report failed hash/compilation checks")
        if metadata.get("target_status") == "solved" and state.get("target_solved") is not True:
            errors.append("programme synthesis overclaims target solved")

        passed = not errors
        audit_paths = [
            canonical / "canonical.json",
            canonical / "claim_ledger.json",
            canonical / "source_scope.json",
            canonical / "proof_coverage.json",
            root / "critique" / "critic_report.tex",
            root / "critique" / "fresh" / "fresh_report.tex",
            root / "critique" / "verdict.json",
        ]
        audit_hashes = {
            relative_posix(path, problem_dir): sha256_file(path) for path in audit_paths
        }
        gate = {
            "schema_version": 1,
            "mode": "programme_strict",
            "passed": passed,
            "promotion_allowed": passed,
            "canonical_synthesis_hash": digest,
            "target_status": metadata.get("target_status"),
            "input_hashes": metadata.get("input_hashes", {}),
            "root_input_manifest_sha256": root_inputs["sha256"],
            "root_input_set_sha256": root_inputs["input_set_sha256"],
            "proof_coverage_manifest_sha256": sha256_file(proof_coverage_path),
            "audit_hashes": audit_hashes,
            "checks": checks,
            "errors": errors,
            "validated_at": utc_now(),
        }
        write_json(gate_path, gate)
        print(json.dumps(gate, indent=2, ensure_ascii=False))
        return 0 if passed else 1
    except (DiscoveryProofsError, OSError) as exc:
        gate = {"schema_version": 1, "mode": "programme_strict", "passed": False, "promotion_allowed": False, "errors": [str(exc)], "validated_at": utc_now()}
        write_json(gate_path, gate)
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
