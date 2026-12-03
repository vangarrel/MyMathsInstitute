#!/usr/bin/env python3
"""Shared deterministic utilities for the discovery-proofs skill."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

PROBLEM_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FAMILY_ID_RE = re.compile(r"^F\d{4,}$")
STATEMENT_ID_RE = re.compile(r"^S\d{4,}$")
ROUND_RE = re.compile(r"^round-(\d{3,})$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
AUDITED_PAYLOAD_BEGIN = "% DP-AUDITED-PAYLOAD-BEGIN"
AUDITED_PAYLOAD_END = "% DP-AUDITED-PAYLOAD-END"


class DiscoveryProofsError(RuntimeError):
    """Raised for deterministic contract violations."""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def read_json(path: Path, *, expected_type: type | tuple[type, ...] | None = None) -> Any:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise DiscoveryProofsError(f"missing required JSON file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise DiscoveryProofsError(f"invalid JSON in {path}: {exc}") from exc
    if expected_type is not None and not isinstance(data, expected_type):
        raise DiscoveryProofsError(
            f"expected {expected_type} in {path}, found {type(data).__name__}"
        )
    return data


def atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def write_json(path: Path, data: Any) -> None:
    atomic_write_text(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def extract_audited_payload(path: Path, statement_id: str) -> bytes:
    """Return the unique marker-delimited theorem/proof payload from a proof TeX file."""

    if not STATEMENT_ID_RE.fullmatch(statement_id):
        raise DiscoveryProofsError(f"invalid statement ID for audited payload: {statement_id}")
    try:
        data = path.read_bytes()
    except FileNotFoundError as exc:
        raise DiscoveryProofsError(f"missing proof TeX for audited payload: {path}") from exc
    begin = f"{AUDITED_PAYLOAD_BEGIN} {statement_id}\n".encode("utf-8")
    end = f"{AUDITED_PAYLOAD_END} {statement_id}".encode("utf-8")
    if data.count(begin) != 1 or data.count(end) != 1:
        raise DiscoveryProofsError(
            f"proof {path} must contain exactly one audited payload marker pair for {statement_id}"
        )
    start = data.index(begin)
    end_start = data.index(end, start + len(begin))
    stop = end_start + len(end)
    if data[stop : stop + 2] == b"\r\n":
        stop += 2
    elif data[stop : stop + 1] == b"\n":
        stop += 1
    payload = data[start:stop]
    if b"\\begin{proof}" not in payload or b"\\end{proof}" not in payload:
        raise DiscoveryProofsError(
            f"audited payload for {statement_id} must contain a complete TeX proof environment"
        )
    return payload


def sha256_paths(paths: Iterable[Path], *, root: Path | None = None) -> dict[str, str]:
    result: dict[str, str] = {}
    for path in sorted({p.resolve() for p in paths}):
        key = str(path.relative_to(root.resolve())) if root and is_within(path, root) else str(path)
        result[key] = sha256_file(path)
    return result


def is_within(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def require_within(path: Path, root: Path, *, label: str = "path") -> Path:
    resolved = path.resolve()
    if not is_within(resolved, root):
        raise DiscoveryProofsError(f"{label} escapes required root {root}: {path}")
    return resolved


def relative_posix(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def next_registry_id(entries: list[dict[str, Any]], key: str, prefix: str) -> str:
    maximum = 0
    for entry in entries:
        value = str(entry.get(key, ""))
        if value.startswith(prefix) and value[len(prefix):].isdigit():
            maximum = max(maximum, int(value[len(prefix):]))
    return f"{prefix}{maximum + 1:04d}"


def find_by_id(entries: list[dict[str, Any]], key: str, value: str) -> dict[str, Any]:
    matches = [entry for entry in entries if entry.get(key) == value]
    if not matches:
        raise DiscoveryProofsError(f"unknown {key}: {value}")
    if len(matches) > 1:
        raise DiscoveryProofsError(f"duplicate {key} in registry: {value}")
    return matches[0]


def normalize_relation(value: str) -> str:
    aliases = {
        "weaker": "strictly_weaker",
        "strictly-weaker": "strictly_weaker",
        "strictly_weaker": "strictly_weaker",
        "equivalent": "equivalent",
        "stronger": "stronger",
        "target": "target",
        "orthogonal": "orthogonal_but_informative",
        "orthogonal-but-informative": "orthogonal_but_informative",
        "orthogonal_but_informative": "orthogonal_but_informative",
    }
    try:
        return aliases[value.strip().lower()]
    except KeyError as exc:
        raise DiscoveryProofsError(f"invalid relation to target: {value}") from exc


def slugify(text: str, *, fallback: str = "result", max_length: int = 70) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return (slug or fallback)[:max_length].rstrip("-")


def tex_escape(text: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(char, char) for char in text)


def load_problem_state(problem_dir: Path) -> dict[str, Any]:
    problem_dir = problem_dir.resolve()
    state = read_json(problem_dir / "state.json", expected_type=dict)
    required = {"problem_id", "title", "problem_source", "profile", "current_round"}
    missing = sorted(required - state.keys())
    if missing:
        raise DiscoveryProofsError(f"state.json missing fields: {missing}")
    return state


def round_number(round_dir: Path) -> int:
    match = ROUND_RE.fullmatch(round_dir.name)
    if not match or round_dir.parent.name != "rounds":
        raise DiscoveryProofsError("round directory must be .../rounds/round-NNN")
    return int(match.group(1))


def problem_dir_from_round(round_dir: Path) -> Path:
    round_number(round_dir)
    return round_dir.resolve().parent.parent


def copy_file(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def replace_tokens(template: str, replacements: dict[str, str]) -> str:
    result = template
    for key, value in replacements.items():
        result = result.replace(f"@@{key}@@", value)
    return result


def run_command(
    command: list[str],
    *,
    cwd: Path,
    timeout: int = 180,
    env: dict[str, str] | None = None,
) -> tuple[int, str]:
    process = subprocess.run(
        command,
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=timeout,
        check=False,
        env=env,
    )
    return process.returncode, process.stdout


def compile_tex_file(
    tex_file: Path,
    *,
    output_dir: Path | None = None,
    timeout: int = 240,
    clean_aux: bool = False,
) -> dict[str, Any]:
    """Freshly compile standalone TeX using latexmk, or a pdflatex fallback."""

    tex_file = tex_file.resolve()
    if not tex_file.is_file():
        raise DiscoveryProofsError(f"TeX file does not exist: {tex_file}")
    tex_sha256_before = sha256_file(tex_file)
    source_dir = tex_file.parent
    source_text = tex_file.read_text(encoding="utf-8", errors="replace")
    uses_biblatex = "biblatex" in source_text
    bibliography_tool_available = bool(shutil.which("biber") if uses_biblatex else shutil.which("bibtex"))
    output_dir = (output_dir or source_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    log_path = output_dir / f"{tex_file.stem}.compile.log"
    pdf_path = output_dir / f"{tex_file.stem}.pdf"

    # Never let a pre-existing PDF or auxiliary file satisfy a compilation gate.
    # The allowlist is deliberately stem-scoped and excludes source inputs.
    generated_suffixes = (
        ".pdf",
        ".aux",
        ".bbl",
        ".bcf",
        ".blg",
        ".fdb_latexmk",
        ".fls",
        ".idx",
        ".ilg",
        ".ind",
        ".lof",
        ".log",
        ".lot",
        ".nav",
        ".out",
        ".run.xml",
        ".snm",
        ".synctex.gz",
        ".toc",
        ".vrb",
        ".xdv",
    )
    removed_preexisting: list[str] = []
    for suffix in generated_suffixes:
        generated = output_dir / f"{tex_file.stem}{suffix}"
        if generated.is_file():
            generated.unlink()
            removed_preexisting.append(str(generated))

    commands: list[list[str]] = []
    chunks: list[str] = []
    returncode = 127
    tool = None

    if shutil.which("latexmk"):
        tool = "latexmk"
        command = [
            "latexmk",
            "-pdf",
            "-interaction=nonstopmode",
            "-halt-on-error",
            "-file-line-error",
        ]
        if not bibliography_tool_available:
            command.append("-bibtex-")
        command.extend([f"-outdir={output_dir}", tex_file.name])
        commands.append(command)
        returncode, output = run_command(command, cwd=source_dir, timeout=timeout)
        chunks.append("$ " + " ".join(command) + "\n" + output)
    elif shutil.which("pdflatex"):
        tool = "pdflatex"
        pdflatex = [
            "pdflatex",
            "-interaction=nonstopmode",
            "-halt-on-error",
            "-file-line-error",
            f"-output-directory={output_dir}",
            tex_file.name,
        ]
        for _ in range(2):
            commands.append(pdflatex)
            returncode, output = run_command(pdflatex, cwd=source_dir, timeout=timeout)
            chunks.append("$ " + " ".join(pdflatex) + "\n" + output)
            if returncode != 0:
                break
        aux = output_dir / f"{tex_file.stem}.aux"
        text = tex_file.read_text(encoding="utf-8", errors="replace")
        if returncode == 0 and "\\bibliography{" in text and aux.is_file() and shutil.which("bibtex"):
            bibtex = ["bibtex", tex_file.stem]
            commands.append(bibtex)
            rc_bib, output = run_command(bibtex, cwd=output_dir, timeout=timeout)
            chunks.append("$ " + " ".join(bibtex) + "\n" + output)
            # BibTeX returns nonzero for an empty bibliography; only rerun when a .bbl exists.
            if (output_dir / f"{tex_file.stem}.bbl").is_file():
                for _ in range(2):
                    commands.append(pdflatex)
                    returncode, output = run_command(pdflatex, cwd=source_dir, timeout=timeout)
                    chunks.append("$ " + " ".join(pdflatex) + "\n" + output)
                    if returncode != 0:
                        break
            elif rc_bib != 0:
                chunks.append("BibTeX produced no bibliography; continuing because TeX may contain no citations.\n")
    else:
        chunks.append("Neither latexmk nor pdflatex is installed.\n")

    log_path.write_text("\n\n".join(chunks), encoding="utf-8")
    passed = returncode == 0 and pdf_path.is_file() and pdf_path.stat().st_size > 0
    if "\\cite" in source_text and not bibliography_tool_available:
        chunks.append("Citations are present but the required bibliography tool is unavailable.\n")
        passed = False
        log_path.write_text("\n\n".join(chunks), encoding="utf-8")

    unresolved_diagnostics: list[str] = []
    engine_log = output_dir / f"{tex_file.stem}.log"
    if engine_log.is_file():
        final_log = engine_log.read_text(encoding="utf-8", errors="replace")
        diagnostic_patterns = {
            "undefined references": r"There were undefined references",
            "undefined citations": r"There were undefined citations|Citation [`'].*?[`'] on page .* undefined",
            "bibliography rerun required": r"Please \(re\)run Biber|Please rerun LaTeX",
            "cross-reference rerun required": r"Rerun to get cross-references right|Label\(s\) may have changed",
        }
        for label, pattern in diagnostic_patterns.items():
            if re.search(pattern, final_log, re.IGNORECASE):
                unresolved_diagnostics.append(label)
    if unresolved_diagnostics:
        passed = False
        chunks.append(
            "Strict compilation rejected unresolved diagnostics: "
            + ", ".join(unresolved_diagnostics)
            + "\n"
        )
        log_path.write_text("\n\n".join(chunks), encoding="utf-8")

    tex_sha256_after = sha256_file(tex_file)
    if tex_sha256_after != tex_sha256_before:
        passed = False
        chunks.append("Compilation changed the TeX source bytes.\n")
        log_path.write_text("\n\n".join(chunks), encoding="utf-8")

    if clean_aux and tool == "latexmk":
        command = ["latexmk", "-c", f"-outdir={output_dir}", tex_file.name]
        rc, output = run_command(command, cwd=source_dir, timeout=timeout)
        with log_path.open("a", encoding="utf-8") as handle:
            handle.write("\n\n$ " + " ".join(command) + "\n" + output)
        if rc not in {0, 12}:
            passed = False

    return {
        "passed": passed,
        "fresh_build": True,
        "tool": tool,
        "returncode": returncode,
        "tex_file": str(tex_file),
        "pdf_file": str(pdf_path) if pdf_path.is_file() else None,
        "pdf_sha256": sha256_file(pdf_path) if pdf_path.is_file() else None,
        "pdf_bytes": pdf_path.stat().st_size if pdf_path.is_file() else 0,
        "tex_sha256_before": tex_sha256_before,
        "tex_sha256_after": tex_sha256_after,
        "removed_preexisting_build_artifacts": removed_preexisting,
        "unresolved_diagnostics": unresolved_diagnostics,
        "compiled_at": utc_now(),
        "log": str(log_path),
        "commands": commands,
    }
