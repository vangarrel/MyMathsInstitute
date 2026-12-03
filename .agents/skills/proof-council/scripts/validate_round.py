#!/usr/bin/env python3
"""Run deterministic ProofCouncil gates for one completed round."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import uuid

from lean_audit import collect as collect_lean_audit
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PLACEHOLDER_PATTERNS = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in (
        r"\bTODO\b",
        r"\bFIXME\b",
        r"\bTBD\b",
        r"OPEN\s+GAP",
        r"UNRESOLVED\s+(?:GAP|ISSUE)",
        r"\\placeholder\b",
        r"\[citation\s+needed\]",
        r"\?\?\?",
    )
]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--round-dir", type=Path, required=True)
    parser.add_argument("--page-limit", type=int)
    parser.add_argument("--timeout", type=int, default=300)
    return parser.parse_args()


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_command(
    command: list[str],
    *,
    cwd: Path,
    timeout: int,
    env: dict[str, str] | None = None,
) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            command,
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        output = f"$ {' '.join(command)}\n{proc.stdout}{proc.stderr}"
        return proc.returncode, output
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout or ""
        stderr = exc.stderr or ""
        return 124, f"$ {' '.join(command)}\nTIMEOUT\n{stdout}{stderr}"
    except FileNotFoundError:
        return 127, f"$ {' '.join(command)}\nCOMMAND NOT FOUND\n"


def count_pdf_pages(pdf_path: Path) -> int | None:
    if shutil.which("pdfinfo"):
        rc, output = run_command(["pdfinfo", str(pdf_path)], cwd=pdf_path.parent, timeout=30)
        if rc == 0:
            match = re.search(r"^Pages:\s*(\d+)\s*$", output, re.MULTILINE)
            if match:
                return int(match.group(1))
    try:
        data = pdf_path.read_bytes()
    except OSError:
        return None
    count = len(re.findall(rb"/Type\s*/Page(?!s)", data))
    return count or None


def compile_latex(round_dir: Path, timeout: int) -> dict[str, Any]:
    build_dir = round_dir / "gate" / "build"
    if build_dir.exists():
        shutil.rmtree(build_dir)
    build_dir.mkdir(parents=True)
    answer = round_dir / "answer.tex"
    log_chunks: list[str] = []
    tool = None
    rc = 127

    env = os.environ.copy()
    path_sep = os.pathsep
    env["TEXINPUTS"] = f"{round_dir}{path_sep}" + env.get("TEXINPUTS", "")
    env["BIBINPUTS"] = f"{round_dir}{path_sep}" + env.get("BIBINPUTS", "")

    if shutil.which("latexmk"):
        tool = "latexmk"
        command = [
            "latexmk",
            "-pdf",
            "-interaction=nonstopmode",
            "-halt-on-error",
            f"-outdir={build_dir}",
            answer.name,
        ]
        rc, output = run_command(command, cwd=round_dir, timeout=timeout, env=env)
        log_chunks.append(output)
    elif shutil.which("pdflatex"):
        tool = "pdflatex"
        command = [
            "pdflatex",
            "-interaction=nonstopmode",
            "-halt-on-error",
            f"-output-directory={build_dir}",
            answer.name,
        ]
        rc, output = run_command(command, cwd=round_dir, timeout=timeout, env=env)
        log_chunks.append(output)
        aux = build_dir / "answer.aux"
        if rc == 0 and aux.is_file():
            aux_text = aux.read_text(encoding="utf-8", errors="replace")
            if "\\bibdata" in aux_text and shutil.which("bibtex"):
                bib_rc, bib_output = run_command(["bibtex", "answer"], cwd=build_dir, timeout=timeout, env=env)
                log_chunks.append(bib_output)
                if bib_rc != 0:
                    rc = bib_rc
            if rc == 0:
                for _ in range(2):
                    rc, output = run_command(command, cwd=round_dir, timeout=timeout, env=env)
                    log_chunks.append(output)
                    if rc != 0:
                        break
    else:
        log_chunks.append("No latexmk or pdflatex executable found.\n")

    pdf_path = build_dir / "answer.pdf"
    passed = rc == 0 and pdf_path.is_file()
    pages = count_pdf_pages(pdf_path) if passed else None
    log_path = round_dir / "gate" / "latex.log"
    log_path.write_text("\n\n".join(log_chunks), encoding="utf-8")
    return {
        "passed": passed,
        "tool": tool,
        "returncode": rc,
        "pages": pages,
        "pdf": str(pdf_path) if pdf_path.is_file() else None,
        "log": str(log_path),
    }


def find_lake_root(start: Path) -> Path | None:
    for candidate in (start, *start.parents):
        if (candidate / "lakefile.lean").is_file() or (candidate / "lakefile.toml").is_file():
            return candidate
    return None


def validate_lean(round_dir: Path, verdict: dict[str, Any], timeout: int) -> dict[str, Any]:
    """Fresh declaration/axiom evidence plus independently attested alignment.

    This gate validates bindings, not the truth of a reviewer's mathematical
    assertions. The root must still inspect the mapping and source provenance.
    """
    lean_root = round_dir / "critic" / "lean"
    lean_files = sorted(p for p in lean_root.rglob("*.lean")
                        if ".lake" not in p.parts and p.name != "lakefile.lean")
    maps = sorted(p for p in lean_root.rglob("claim_map.json") if ".lake" not in p.parts)
    cfg = verdict.get("lean") if isinstance(verdict.get("lean"), dict) else {}
    required = bool(cfg.get("required_for_acceptance", False))
    attempted = bool(lean_files or maps)
    results: list[dict[str, Any]] = []
    if attempted and not maps:
        results.append({"passed": False, "errors": ["No claim_map.json for attempted Lean task"]})
    for map_path in maps:
        errors: list[str] = []
        item: dict[str, Any] = {"claim_map": str(map_path), "errors": errors}
        try:
            mapping = read_json(map_path)
            if not isinstance(mapping, dict):
                raise ValueError("claim map must be an object")
            for key in ("natural_claim_id", "natural_statement", "lean_declaration", "lean_file"):
                if not isinstance(mapping.get(key), str) or not mapping[key].strip():
                    raise ValueError(f"claim map missing {key}")
            if not isinstance(mapping.get("assumption_mapping"), list):
                raise ValueError("claim map needs explicit assumption_mapping, possibly empty")
            source = (map_path.parent / mapping["lean_file"]).resolve()
            if not source.is_relative_to(lean_root.resolve()) or not source.is_file():
                raise ValueError("mapped Lean source must exist inside critic/lean")
            source_hash, proof_hash, map_hash = sha256(source), sha256(round_dir / "answer.tex"), sha256(map_path)
            if mapping.get("lean_source_sha256") != source_hash or mapping.get("canonical_proof_sha256") != proof_hash:
                raise ValueError("claim map source or canonical proof hash is stale")
            coverage = mapping.get("coverage")
            if coverage not in {"exact", "stronger"} or mapping.get("uses_axioms_or_sorry") is not False:
                raise ValueError("mapped claim lacks exact/justified stronger coverage or declares disallowed trust")
            review_name = mapping.get("alignment_review")
            if not isinstance(review_name, str) or not review_name:
                raise ValueError("missing independent alignment review")
            review_path = (map_path.parent / review_name).resolve()
            if not review_path.is_relative_to(lean_root.resolve()):
                raise ValueError("alignment review must be archived inside critic/lean")
            review_hash = sha256(review_path)
            item["alignment_review_sha256"] = review_hash
            review = read_json(review_path)
            if not isinstance(review, dict):
                raise ValueError("alignment review must be an object")
            if (review.get("verdict") != "accept" or review.get("coverage") != coverage
                    or review.get("canonical_proof_sha256") != proof_hash
                    or review.get("lean_source_sha256") != source_hash
                    or review.get("claim_map_sha256") != map_hash):
                raise ValueError("alignment review does not accept the exact current claim map/source/proof")
            if (not isinstance(review.get("reviewer"), str) or not review["reviewer"].strip()
                    or not isinstance(review.get("formalizer"), str) or not review["formalizer"].strip()
                    or review["reviewer"].strip() == review["formalizer"].strip()
                    or not isinstance(review.get("reason"), str) or not review["reason"].strip()):
                raise ValueError("alignment review requires distinct reviewer/formalizer and mathematical reason")
            if coverage == "stronger" and (not isinstance(review.get("implication"), str) or not review["implication"].strip()):
                raise ValueError("stronger coverage needs an audited implication")
            lake_root = find_lake_root(source.parent)
            if lake_root is None:
                raise ValueError("formal audit requires a prepared pinned Lake project")
            audit_dir = round_dir / "gate" / "lean-audits" / uuid.uuid4().hex
            lake = mapping.get("lake_executable", "lake")
            if not isinstance(lake, str):
                raise ValueError("lake_executable must be a string")
            audit = collect_lean_audit(lake_root.resolve(), source, [mapping["lean_declaration"]],
                                       audit_dir, lake, min(timeout, 60))
            item.update({"file": str(source), "coverage": coverage, "audit": str(audit_dir / "audit.json"),
                         "formal_evidence_passed": audit["formal_evidence_passed"]})
            if audit.get("formal_evidence_passed") is not True:
                errors.extend(audit.get("errors") or ["formal declaration/axiom audit failed"])
            if (sha256(source) != source_hash or sha256(map_path) != map_hash
                    or sha256(round_dir / "answer.tex") != proof_hash
                    or sha256(review_path) != review_hash):
                errors.append("source, mapping, review or canonical proof changed during audit")
        except (OSError, ValueError, TypeError, KeyError) as exc:
            errors.append(str(exc))
        item["passed"] = not errors
        results.append(item)
    evidence_passed = (not attempted) or (bool(results) and all(x["passed"] for x in results))
    gate_passed = evidence_passed and attempted if required else True
    log_path = round_dir / "gate" / "lean.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return {"passed": evidence_passed, "gate_passed": gate_passed,
            "required": required, "attempted": attempted, "tasks": results,
            "log": str(log_path)}


def main() -> int:
    args = parse_args()
    round_dir = args.round_dir.resolve()
    gate_dir = round_dir / "gate"
    gate_dir.mkdir(parents=True, exist_ok=True)

    required_paths = [
        round_dir / "answer.tex",
        round_dir / "research_notes.tex",
        round_dir / "references.bib",
        round_dir / "critic" / "critic_report.tex",
        round_dir / "critic" / "verdict.json",
        round_dir / "round_manifest.json",
    ]
    missing = [str(path) for path in required_paths if not path.is_file()]
    required_check = {"passed": not missing, "missing": missing}

    verdict: dict[str, Any] = {}
    verdict_error = None
    if not missing:
        try:
            verdict = read_json(round_dir / "critic" / "verdict.json")
        except (OSError, json.JSONDecodeError) as exc:
            verdict_error = str(exc)
    else:
        verdict_error = "required files missing"

    verdict_passed = (
        verdict_error is None
        and verdict.get("consensus") == "accept"
        and verdict.get("fresh_critic") == "accept"
        and verdict.get("answer_ready") is True
        and not verdict.get("fatal_issues")
        and not verdict.get("major_issues")
        and not verdict.get("council_questions_pending")
    )
    verdict_check = {
        "passed": verdict_passed,
        "error": verdict_error,
        "consensus": verdict.get("consensus"),
        "fresh_critic": verdict.get("fresh_critic"),
        "answer_ready": verdict.get("answer_ready"),
    }

    answer_text = ""
    if (round_dir / "answer.tex").is_file():
        answer_text = (round_dir / "answer.tex").read_text(encoding="utf-8", errors="replace")
    full_document = all(token in answer_text for token in ("\\documentclass", "\\begin{document}", "\\end{document}"))
    placeholder_matches: list[str] = []
    for pattern in PLACEHOLDER_PATTERNS:
        if pattern.search(answer_text):
            placeholder_matches.append(pattern.pattern)
    placeholder_check = {
        "passed": bool(answer_text) and full_document and not placeholder_matches,
        "full_document": full_document,
        "matches": placeholder_matches,
    }

    latex_check = compile_latex(round_dir, args.timeout) if answer_text else {
        "passed": False,
        "tool": None,
        "returncode": None,
        "pages": None,
        "pdf": None,
        "log": None,
    }
    lean_check = validate_lean(round_dir, verdict, args.timeout)

    pages = latex_check.get("pages")
    if args.page_limit is None:
        page_check = {"passed": True, "limit": None, "pages": pages}
    else:
        page_check = {
            "passed": pages is not None and pages <= args.page_limit,
            "limit": args.page_limit,
            "pages": pages,
        }

    checks = {
        "required_files": required_check,
        "verdict": verdict_check,
        "answer_contract": placeholder_check,
        "latex": latex_check,
        "lean": lean_check,
        "page_limit": page_check,
    }
    passed = all(
        (
            required_check["passed"],
            verdict_check["passed"],
            placeholder_check["passed"],
            latex_check["passed"],
            lean_check["gate_passed"],
            page_check["passed"],
        )
    )

    gate = {
        "schema_version": 1,
        "mode": "strict",
        "passed": passed,
        "round_dir": str(round_dir),
        "checks": checks,
        "generated_at": utc_now(),
    }
    gate_path = gate_dir / "gate.json"
    gate_path.write_text(json.dumps(gate, indent=2) + "\n", encoding="utf-8")

    manifest_path = round_dir / "round_manifest.json"
    if manifest_path.is_file():
        try:
            manifest = read_json(manifest_path)
            manifest.setdefault("phases", {})["gate"] = "complete" if passed else "failed"
            manifest["status"] = "accepted" if passed else "gate_failed"
            manifest["updated_at"] = utc_now()
            manifest["canonical_hashes"] = {
                path.name: sha256(path) for path in required_paths if path.is_file()
            }
            manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        except (OSError, json.JSONDecodeError):
            pass

    print(json.dumps({"passed": passed, "gate": str(gate_path)}, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
