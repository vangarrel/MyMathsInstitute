#!/usr/bin/env python3
"""Build the bundled LaTeX convention in separate, checked document modes.

Requires Python >=3.9 and pdflatex. Uses no network and never edits the source.
This is a compilation check, not a mathematical or visual review. Run untrusted
TeX only inside an approved sandbox, even with shell escape disabled.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Sequence

MODES = ("handout", "board", "lecturer")
SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.tex\Z")


class BuildError(RuntimeError):
    """A source, toolchain, or compilation validation error."""


def inspect_log(log: str) -> dict[str, Any]:
    """Report layout warnings; flag reference failures after the final pass."""
    unresolved = bool(
        "There were undefined references" in log
        or re.search(r"\b(?:Reference|Citation)\b.{0,500}?\bundefined\b", log, re.S)
    )
    duplicate_labels = bool(
        "There were multiply-defined labels" in log
        or re.search(r"Label .{0,250}?multiply defined", log, re.S)
    )
    rerun_needed = "Rerun to get cross-references right" in log
    overfull = re.findall(r"Overfull \\[hv]box[^\n]*", log)
    warnings = re.findall(r"(?:LaTeX|Package [^\n]+) Warning:[^\n]*", log)
    return {
        "undefined_references_or_citations": unresolved,
        "duplicate_labels": duplicate_labels,
        "cross_references_need_rerun": rerun_needed,
        "overfull_boxes": overfull,
        "other_warnings": warnings,
    }


def build_notes(
    source: Path,
    out_dir: Path,
    modes: Sequence[str] = ("handout", "board"),
    *,
    force: bool = False,
    timeout: int = 60,
) -> dict[str, Any]:
    """Compile all requested modes before publishing any successful output."""
    source = source.expanduser().resolve()
    out_dir = out_dir.expanduser().resolve()
    if not source.is_file():
        raise BuildError(f"Source file not found: {source}")
    if not SAFE_NAME.fullmatch(source.name):
        raise BuildError("Use a .tex filename containing only ASCII letters, digits, _, -, and dots.")
    if r"\NotesMode" not in source.read_text(encoding="utf-8"):
        raise BuildError("Source must support the template's \\NotesMode convention.")
    modes = tuple(modes)
    if not modes or len(set(modes)) != len(modes) or any(m not in MODES for m in modes):
        raise BuildError("Choose distinct modes from: handout, board, lecturer.")
    if timeout <= 0:
        raise BuildError("The per-pass timeout must be positive.")
    engine = shutil.which("pdflatex")
    if engine is None:
        raise BuildError("pdflatex is unavailable. Deliver the .tex source or use an approved TeX toolchain.")
    if out_dir.exists() and not out_dir.is_dir():
        raise BuildError(f"Output path is not a directory: {out_dir}")

    targets = [out_dir / f"{source.stem}-{m}{ext}" for m in modes for ext in (".pdf", ".log")]
    report_path = out_dir / f"{source.stem}-build.json"
    collisions = [p for p in [*targets, report_path] if p.exists()]
    if collisions and not force:
        raise BuildError("Refusing to overwrite generated outputs; use --force after review: "
                         + ", ".join(p.name for p in collisions))

    report: dict[str, Any] = {
        "source": str(source),
        "engine": "pdflatex",
        "passes_per_mode": 3,
        "shell_escape": False,
        "mathematics_verified": False,
        "visual_review_performed": False,
        "timing_rehearsed": False,
        "modes": {},
    }
    # Relative source inputs resolve from the source's own project directory.
    # Additional TeX search paths remain subject to the user's TeX configuration.
    env = os.environ.copy()
    staged: list[tuple[Path, Path]] = []
    with tempfile.TemporaryDirectory(prefix="serre-notes-build-") as temporary:
        work = Path(temporary)
        for mode in modes:
            mode_dir = work / mode
            mode_dir.mkdir()
            wrapper = mode_dir / "driver.tex"
            wrapper.write_text(
                "\\def\\NotesMode{" + mode + "}\n\\input{" + source.name + "}\n",
                encoding="utf-8",
            )
            command = [engine, "-no-shell-escape", "-interaction=nonstopmode",
                       "-halt-on-error", "-file-line-error",
                       f"-output-directory={mode_dir}", str(wrapper)]
            for run in range(1, 4):
                try:
                    result = subprocess.run(
                        command, cwd=source.parent, env=env, check=False,
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                        text=True, encoding="utf-8", errors="replace", timeout=timeout,
                    )
                except subprocess.TimeoutExpired as exc:
                    raise BuildError(f"{mode}: TeX timed out on pass {run} after {timeout} seconds.") from exc
                if result.returncode:
                    tail = "\n".join(result.stdout.splitlines()[-45:])
                    raise BuildError(f"{mode}: TeX failed on pass {run}.\n{tail}")
            log_path = mode_dir / "driver.log"
            pdf_path = mode_dir / "driver.pdf"
            if not log_path.exists() or not pdf_path.exists():
                raise BuildError(f"{mode}: TeX did not produce a PDF and log.")
            if not pdf_path.read_bytes().startswith(b"%PDF-"):
                raise BuildError(f"{mode}: output does not have a PDF header.")
            findings = inspect_log(log_path.read_text(encoding="utf-8", errors="replace"))
            if findings["undefined_references_or_citations"]:
                raise BuildError(f"{mode}: unresolved reference or citation after three TeX passes.")
            if findings["duplicate_labels"]:
                raise BuildError(f"{mode}: duplicate labels in final TeX log.")
            if findings["cross_references_need_rerun"]:
                raise BuildError(f"{mode}: references are not stable after three TeX passes.")
            destination = out_dir / f"{source.stem}-{mode}.pdf"
            report["modes"][mode] = {
                "pdf": str(destination),
                "status": "compiled_with_warnings" if findings["overfull_boxes"] or findings["other_warnings"] else "compiled",
                **findings,
            }
            staged.extend(((pdf_path, destination),
                           (log_path, out_dir / f"{source.stem}-{mode}.log")))
        out_dir.mkdir(parents=True, exist_ok=True)
        for origin, destination in staged:
            shutil.copy2(origin, destination)
        report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="LaTeX source using the NotesMode convention")
    parser.add_argument("--out-dir", type=Path, required=True, help="Destination for PDFs, logs, and JSON report")
    parser.add_argument("--modes", nargs="+", choices=MODES, default=["handout", "board"])
    parser.add_argument("--force", action="store_true", help="Replace this source's known generated outputs")
    parser.add_argument("--timeout", type=int, default=60, help="Timeout in seconds for each TeX pass")
    args = parser.parse_args(argv)
    try:
        report = build_notes(args.source, args.out_dir, args.modes,
                             force=args.force, timeout=args.timeout)
    except (BuildError, OSError, UnicodeError) as exc:
        print(f"Build error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
