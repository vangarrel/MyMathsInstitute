#!/usr/bin/env python3
"""Compile one TeX artifact deterministically and emit a JSON report."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tex", type=Path, required=True)
    parser.add_argument("--outdir", type=Path)
    parser.add_argument("--timeout", type=int, default=300)
    return parser.parse_args()


def run(command: list[str], *, cwd: Path, timeout: int, env: dict[str, str]) -> tuple[int, str]:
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
        return proc.returncode, f"$ {' '.join(command)}\n{proc.stdout}{proc.stderr}"
    except subprocess.TimeoutExpired as exc:
        return 124, f"$ {' '.join(command)}\nTIMEOUT\n{exc.stdout or ''}{exc.stderr or ''}"
    except FileNotFoundError:
        return 127, f"$ {' '.join(command)}\nCOMMAND NOT FOUND\n"


def page_count(pdf: Path) -> int | None:
    if shutil.which("pdfinfo"):
        try:
            proc = subprocess.run(
                ["pdfinfo", str(pdf)],
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
            if proc.returncode == 0:
                match = re.search(r"^Pages:\s*(\d+)\s*$", proc.stdout, re.MULTILINE)
                if match:
                    return int(match.group(1))
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass
    try:
        data = pdf.read_bytes()
    except OSError:
        return None
    count = len(re.findall(rb"/Type\s*/Page(?!s)", data))
    return count or None


def main() -> int:
    args = parse_args()
    tex = args.tex.resolve()
    if not tex.is_file():
        print(f"error: TeX file does not exist: {tex}", file=sys.stderr)
        return 2

    outdir = (args.outdir.resolve() if args.outdir else tex.parent / "build")
    if outdir.exists():
        shutil.rmtree(outdir)
    outdir.mkdir(parents=True)

    env = os.environ.copy()
    env["TEXINPUTS"] = f"{tex.parent}{os.pathsep}" + env.get("TEXINPUTS", "")
    env["BIBINPUTS"] = f"{tex.parent}{os.pathsep}" + env.get("BIBINPUTS", "")

    logs: list[str] = []
    tool: str | None = None
    returncode = 127
    if shutil.which("latexmk"):
        tool = "latexmk"
        command = [
            "latexmk",
            "-pdf",
            "-interaction=nonstopmode",
            "-halt-on-error",
            f"-outdir={outdir}",
            tex.name,
        ]
        returncode, output = run(command, cwd=tex.parent, timeout=args.timeout, env=env)
        logs.append(output)
    elif shutil.which("pdflatex"):
        tool = "pdflatex"
        command = [
            "pdflatex",
            "-interaction=nonstopmode",
            "-halt-on-error",
            f"-output-directory={outdir}",
            tex.name,
        ]
        for _ in range(3):
            returncode, output = run(command, cwd=tex.parent, timeout=args.timeout, env=env)
            logs.append(output)
            if returncode != 0:
                break
    else:
        logs.append("No latexmk or pdflatex executable found.\n")

    pdf = outdir / f"{tex.stem}.pdf"
    passed = returncode == 0 and pdf.is_file()
    log = outdir / f"{tex.stem}.compile.log"
    log.write_text("\n\n".join(logs), encoding="utf-8")
    report = {
        "schema_version": 1,
        "passed": passed,
        "tex": str(tex),
        "tool": tool,
        "returncode": returncode,
        "pdf": str(pdf) if pdf.is_file() else None,
        "pages": page_count(pdf) if passed else None,
        "log": str(log),
    }
    report_path = outdir / f"{tex.stem}.compile.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
