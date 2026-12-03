#!/usr/bin/env python3
"""Compile and freeze an exact canonical proof snapshot for hash-bound criticism."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

from _common import (
    DiscoveryProofsError,
    STATEMENT_ID_RE,
    compile_tex_file,
    extract_audited_payload,
    find_by_id,
    read_json,
    relative_posix,
    sha256_file,
    sha256_bytes,
    utc_now,
    write_json,
)

PLACEHOLDERS = [
    re.compile(r"@@[A-Z0-9_]+@@"),
    re.compile(r"\bTODO\b", re.IGNORECASE),
    re.compile(r"\bTBD\b", re.IGNORECASE),
    re.compile(r"\bFIXME\b", re.IGNORECASE),
    re.compile(r"proof\s+to\s+be\s+supplied", re.IGNORECASE),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem-dir", type=Path, required=True)
    parser.add_argument("--round-dir", type=Path, required=True)
    parser.add_argument("--statement-id", required=True)
    parser.add_argument("--canonical-author", required=True)
    parser.add_argument("--author-teams", nargs="+")
    parser.add_argument("--formal-required", action="store_true")
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if not STATEMENT_ID_RE.fullmatch(args.statement_id):
            raise DiscoveryProofsError("statement ID must have form S0001")
        problem_dir = args.problem_dir.resolve()
        round_dir = args.round_dir.resolve()
        if round_dir.parent.parent != problem_dir:
            raise DiscoveryProofsError("round directory does not belong to problem directory")
        canonical_dir = round_dir / "03-proof" / "statements" / args.statement_id / "canonical"
        proof_path = canonical_dir / "proof.tex"
        references_path = canonical_dir / "references.bib"
        metadata_path = canonical_dir / "canonical.json"
        if not all(path.is_file() for path in (proof_path, references_path, metadata_path)):
            raise DiscoveryProofsError("canonical proof capsule is incomplete")
        metadata = read_json(metadata_path, expected_type=dict)
        if metadata.get("frozen") and not args.force:
            raise DiscoveryProofsError("proof is already frozen; use --force only for a new hash and rerun all critics")
        proof_text = proof_path.read_text(encoding="utf-8")
        markers = sorted({match.group(0) for pattern in PLACEHOLDERS for match in pattern.finditer(proof_text)})
        if markers:
            raise DiscoveryProofsError(f"proof contains unresolved placeholders: {markers}")
        audited_payload = extract_audited_payload(proof_path, args.statement_id)
        audited_payload_hash = sha256_bytes(audited_payload)
        result = compile_tex_file(proof_path, output_dir=canonical_dir)
        if not result["passed"]:
            raise DiscoveryProofsError(f"proof compilation failed; see {result['log']}")

        proof_hash = sha256_file(proof_path)
        references_hash = sha256_file(references_path)
        snapshot_path = canonical_dir / "snapshots" / f"proof-{proof_hash}.tex"
        if snapshot_path.exists() and sha256_file(snapshot_path) != proof_hash:
            raise DiscoveryProofsError("existing snapshot path has inconsistent contents")
        shutil.copy2(proof_path, snapshot_path)

        source_scope_path = canonical_dir / "source_scope.json"
        source_scope = read_json(source_scope_path, expected_type=dict)
        source_hashes: dict[str, str] = {}
        for entry in source_scope.get("entries", []):
            source_value = entry.get("source_path")
            if not source_value:
                if entry.get("load_bearing"):
                    raise DiscoveryProofsError("load-bearing source entry lacks source_path")
                continue
            source = Path(source_value)
            if not source.is_absolute():
                source = problem_dir / source
            source = source.resolve()
            if not source.is_file():
                raise DiscoveryProofsError(f"source-scope file does not exist: {source}")
            try:
                rel = relative_posix(source, problem_dir)
            except ValueError as exc:
                raise DiscoveryProofsError("source-scope files must be archived in the problem workspace") from exc
            digest = sha256_file(source)
            source_hashes[rel] = digest
            entry["source_path"] = rel
            entry["source_sha256"] = digest
        source_scope["canonical_proof_hash"] = proof_hash
        source_scope["updated_at"] = utc_now()
        write_json(source_scope_path, source_scope)

        claim_ledger_path = canonical_dir / "claim_ledger.json"
        claim_ledger = read_json(claim_ledger_path, expected_type=dict)
        claim_ledger["canonical_proof_hash"] = proof_hash
        claim_ledger["updated_at"] = utc_now()
        write_json(claim_ledger_path, claim_ledger)

        author_teams = args.author_teams or metadata.get("author_teams", [])
        if len(set(author_teams)) < 2:
            raise DiscoveryProofsError("freezing a load-bearing proof requires at least two independent author teams")
        metadata.update(
            {
                "proof_sha256": proof_hash,
                "audited_payload_sha256": audited_payload_hash,
                "audited_payload_bytes": len(audited_payload),
                "references_sha256": references_hash,
                "snapshot_path": relative_posix(snapshot_path, problem_dir),
                "frozen": True,
                "frozen_at": utc_now(),
                "canonical_author": args.canonical_author,
                "author_teams": list(dict.fromkeys(author_teams)),
                "formal_required": bool(args.formal_required),
                "source_hashes": source_hashes,
                "compile_result": result,
            }
        )
        write_json(metadata_path, metadata)
        (canonical_dir / "canonical.sha256").write_text(f"{proof_hash}  proof.tex\n", encoding="utf-8")

        critic_root = round_dir / "04-critique" / "statements" / args.statement_id
        report_path = critic_root / "critic_report.tex"
        if report_path.is_file():
            report = report_path.read_text(encoding="utf-8").replace("UNFROZEN", proof_hash)
            report_path.write_text(report, encoding="utf-8")
        verdict_path = critic_root / "verdict.json"
        verdict = read_json(verdict_path, expected_type=dict)
        verdict["canonical_proof_hash"] = proof_hash
        verdict["canonical_author"] = args.canonical_author
        verdict["author_teams"] = list(dict.fromkeys(author_teams))
        verdict["source_hashes"] = source_hashes
        verdict["updated_at"] = utc_now()
        write_json(verdict_path, verdict)

        registry_path = problem_dir / "portfolio" / "statement_registry.json"
        registry = read_json(registry_path, expected_type=dict)
        statement = find_by_id(registry.get("statements", []), "statement_id", args.statement_id)
        statement["canonical_hash"] = proof_hash
        statement.setdefault("history", []).append(
            {
                "at": utc_now(),
                "action": "canonical_proof_frozen",
                "round": int(round_dir.name.split("-")[-1]),
                "hash": proof_hash,
                "canonical_author": args.canonical_author,
            }
        )
        registry["updated_at"] = utc_now()
        write_json(registry_path, registry)

        print(
            json.dumps(
                {
                    "statement_id": args.statement_id,
                    "canonical_proof_hash": proof_hash,
                    "audited_payload_sha256": audited_payload_hash,
                    "snapshot": str(snapshot_path),
                    "compile": result,
                },
                indent=2,
            )
        )
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
