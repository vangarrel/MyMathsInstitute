"""Validate formal-evidence provenance; this does not replay or prove its contents."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

REQUIRED_KINDS = {
    "formal_source", "claim_map", "compiler_log", "formal_report",
    "alignment_review", "environment_manifest",
}


def _artifact_path(root: Path, value: Any) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("artifact path must be a nonempty string")
    path = (root / value).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"artifact path escapes problem workspace: {value}")
    if not path.is_file():
        raise ValueError(f"missing formal artifact: {value}")
    return path


def _object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path.name}")
    return value


def validate_formal_binding(
    problem_dir: Path, summary_path: Any, statement_id: str,
    proof_hash: str, canonical_author: str,
) -> dict[str, Any]:
    errors: list[str] = []
    artifacts: dict[str, tuple[Path, str]] = {}
    try:
        root = problem_dir.resolve()
        summary = _object(_artifact_path(root, summary_path))
        if summary.get("statement_id") != statement_id:
            errors.append("formal summary statement ID mismatch")
        if summary.get("canonical_proof_hash") != proof_hash:
            errors.append("formal summary canonical proof hash mismatch")
        if summary.get("passed") is not True or summary.get("coverage") not in {"exact", "stronger"}:
            errors.append("formal summary must pass with exact or stronger coverage")
        formal_author = summary.get("formal_author")
        if not isinstance(formal_author, str) or not formal_author.strip():
            errors.append("formal summary must identify its formal author")
        entries = summary.get("artifacts")
        if not isinstance(entries, list):
            raise ValueError("formal summary artifacts must be a list")
        for entry in entries:
            if not isinstance(entry, dict):
                errors.append("formal artifact record must be an object")
                continue
            kind = entry.get("kind")
            if not isinstance(kind, str) or not kind.strip():
                errors.append("formal artifact kind must be a nonempty string")
                continue
            if kind in artifacts:
                errors.append(f"duplicate formal artifact kind: {kind}")
                continue
            try:
                path = _artifact_path(root, entry.get("path"))
                digest = entry.get("sha256")
                if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                    raise ValueError(f"invalid SHA-256 for {kind}")
                if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                    raise ValueError(f"formal artifact hash mismatch: {kind}")
                artifacts[kind] = (path, digest)
            except (OSError, ValueError, RuntimeError) as exc:
                errors.append(str(exc))
        for kind in sorted(REQUIRED_KINDS - artifacts.keys()):
            errors.append(f"missing verified formal artifact kind: {kind}")
        if "alignment_review" in artifacts:
            review = _object(artifacts["alignment_review"][0])
            reviewer = review.get("reviewer")
            if not isinstance(reviewer, str) or not reviewer.strip():
                errors.append("alignment review must identify its reviewer")
            elif reviewer in {formal_author, canonical_author}:
                errors.append("alignment reviewer must differ from formal and canonical authors")
            if review.get("statement_id") != statement_id or review.get("canonical_proof_hash") != proof_hash:
                errors.append("alignment review claim/proof binding mismatch")
            for kind in ("formal_source", "claim_map"):
                if kind in artifacts and review.get(f"{kind}_sha256") != artifacts[kind][1]:
                    errors.append(f"alignment review {kind} hash mismatch")
            if review.get("verdict") != "accept":
                errors.append("alignment review does not accept")
            coverage = review.get("coverage")
            if coverage not in {"exact", "stronger"} or coverage != summary.get("coverage"):
                errors.append("alignment review coverage must match exact/stronger summary coverage")
            implication = review.get("stronger_implication")
            if coverage == "stronger" and (not isinstance(implication, str) or not implication.strip()):
                errors.append("stronger alignment requires an explicit implication argument")
    except (OSError, ValueError, TypeError, RuntimeError) as exc:
        errors.append(f"invalid formal evidence: {exc}")
    return {"passed": not errors, "errors": errors, "statement_id": statement_id,
            "canonical_proof_hash": proof_hash,
            "validated_artifact_kinds": sorted(artifacts),
            "scope": "provenance and alignment-attestation checks; fresh replay and semantic audit still required"}
