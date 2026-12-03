#!/usr/bin/env python3
"""Capture named Lean declaration evidence in an existing pinned Lake project.

This is a compiler-evidence collector, not a theorem alignment or acceptance test.
Run only with a trusted local toolchain/project: Lean and lakefile.lean execute code.
The assigned source is re-elaborated; imported .olean files are existing artifacts.
No toolchain installation, dependency update, or dependency build is requested.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import uuid

ALLOWED_AXIOMS = frozenset({"propext", "Classical.choice", "Quot.sound"})
# Deliberately conservative: Unicode/escaped Lean identifiers require manual audit.
NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_']*(?:\.[A-Za-z_][A-Za-z0-9_']*)*\Z")
PIN = re.compile(r"(?:leanprover/lean4:)?v(\d+\.\d+\.\d+(?:-rc\d+)?)\Z")
METADATA = ("lean-toolchain", "lakefile.lean", "lakefile.toml", "lake-manifest.json")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_record(path: Path) -> dict:
    try:
        data = path.read_bytes()
        return {"path": str(path), "sha256": digest(data), "bytes": len(data)}
    except OSError as exc:
        return {"path": str(path), "error": str(exc)}


def snapshot(project: Path, source: Path) -> dict:
    return {"source": file_record(source),
            "project_metadata": {p: file_record(project / p) for p in METADATA}}


def run_command(argv: list[str], cwd: Path, timeout: float) -> dict:
    """Bound the entire child process group, including children on POSIX."""
    result = {"argv": argv, "cwd": str(cwd), "timeout_seconds": timeout,
              "stdout": "", "stderr": "", "returncode": None, "timed_out": False}
    try:
        proc = subprocess.Popen(argv, cwd=cwd, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, start_new_session=True)
        try:
            out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            result["timed_out"] = True
            if os.name == "posix":
                os.killpg(proc.pid, signal.SIGKILL)
            else:
                proc.kill()
            try:
                out, err = proc.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                proc.stdout.close()
                proc.stderr.close()
                result["error"] = "Output pipes did not close after termination"
                return result
        result.update(stdout=out.decode("utf-8", "replace"),
                      stderr=err.decode("utf-8", "replace"), returncode=proc.returncode)
    except OSError as exc:
        result["error"] = str(exc)
    return result


def succeeded(result: dict) -> bool:
    return result["returncode"] == 0 and not result["timed_out"] and "error" not in result


def marker(token: str, index: int, phase: str) -> str:
    return f"LEAN_AUDIT_{token}_{index}_{phase}"


def append_commands(names: list[str], token: str) -> str:
    lines = ["", "-- Generated audit commands; original source above is unmodified.",
             "set_option pp.all true", "set_option pp.fullNames true"]
    for i, name in enumerate(names):
        lines += [f'#eval IO.println "{marker(token, i, "TYPE")}"',
                  f"#check (@_root_.{name})",
                  f'#eval IO.println "{marker(token, i, "AXIOMS")}"',
                  "set_option pp.universes false in",
                  f"#print axioms _root_.{name}",
                  f'#eval IO.println "{marker(token, i, "END")}"']
    return "\n".join(lines) + "\n"


def parse_evidence(stdout: str, names: list[str], token: str) -> list[dict]:
    """Accept only exactly delimited, recognized compiler reports for every name."""
    results = []
    lines = stdout.splitlines()
    for i, name in enumerate(names):
        item = {"declaration": name, "evidence_passed": False}
        try:
            positions = []
            for phase in ("TYPE", "AXIOMS", "END"):
                found = [j for j, line in enumerate(lines) if line.strip() == marker(token, i, phase)]
                if len(found) != 1:
                    raise ValueError(f"Expected exactly one {phase} marker")
                positions.append(found[0])
            a, b, c = positions
            if not a < b < c:
                raise ValueError("Out-of-order report markers")
            type_text = "\n".join(lines[a+1:b]).strip()
            # With implicit arguments, #check (@name) retains the leading @.
            # Level parameters may also appear between the name and colon.
            type_pattern = r"@?" + re.escape(name) + r"(?:\.\{[^\n]*\})?\s*:\s*\S[\s\S]*"
            if not re.fullmatch(type_pattern, type_text):
                raise ValueError("Absent or unrecognized elaborated type output")
            ax_text = "\n".join(lines[b+1:c]).strip()
            prefix = "'" + name + "'"
            if ax_text == prefix + " does not depend on any axioms":
                axioms = []
            else:
                match = re.fullmatch(re.escape(prefix) + r" depends on axioms:\s*\[([^\[\]]*)\]", ax_text)
                if not match:
                    raise ValueError("Absent or unrecognized axiom output")
                raw = match.group(1).strip()
                axioms = [v.strip() for v in raw.split(",")] if raw else []
                if any(not NAME.fullmatch(v) for v in axioms) or len(set(axioms)) != len(axioms):
                    raise ValueError("Unrecognized or duplicate axiom names")
            rejected = sorted(set(axioms) - ALLOWED_AXIOMS)
            item.update(elaborated_type_output=type_text, axioms_output=ax_text,
                        transitive_axioms=axioms, rejected_axioms=rejected,
                        evidence_passed=not rejected)
            if rejected:
                item["error"] = "Axioms outside the default trust policy"
        except ValueError as exc:
            item["error"] = str(exc)
        results.append(item)
    return results


def validate_project(project: Path) -> str:
    pin = (project / "lean-toolchain").read_text().strip()
    match = PIN.fullmatch(pin)
    if not match:
        raise ValueError("lean-toolchain must pin an exact Lean release (vX.Y.Z or vX.Y.Z-rcN)")
    if not any((project / name).is_file() for name in ("lakefile.lean", "lakefile.toml")):
        raise ValueError("Existing Lake configuration is required")
    manifest = json.loads((project / "lake-manifest.json").read_text())
    if not isinstance(manifest, dict) or not isinstance(manifest.get("packages"), list):
        raise ValueError("Existing Lake manifest with a packages list is required")
    package_dir = project / manifest.get("packagesDir", ".lake/packages")
    for package in manifest["packages"]:
        if not isinstance(package, dict):
            raise ValueError("Every dependency manifest entry must be an object")
        kind = package.get("type")
        if kind == "git":
            if not re.fullmatch(r"[0-9a-fA-F]{40}", package.get("rev", "")):
                raise ValueError("Every git dependency must have a pinned full revision")
            location = package_dir / package["name"]
        elif kind == "path":
            location = project / package["dir"]
        else:
            raise ValueError("Unrecognized dependency manifest entry")
        if not location.is_dir():
            raise ValueError(f"Dependency is not already available: {location}")
    return match.group(1)


def collect(project: Path, source: Path, names: list[str], output: Path,
            lake: str, timeout: float) -> dict:
    """Write a fresh evidence directory, never overwrite an earlier audit."""
    output.mkdir(parents=True, exist_ok=False)
    report = {"schema_version": 1, "formal_evidence_passed": False,
              "theorem_alignment": "not_assessed", "acceptance": "not_assessed",
              "scope": "Re-elaboration of assigned source; elaborated named types and transitive axioms",
              "limitations": ["Requires a trusted compiler and trusted project configuration.",
                              "Imported prebuilt artifacts are not rebuilt or individually hash-pinned by this helper.",
                              "No correspondence to an informal theorem, hypothesis completeness, or mathematical acceptance is established.",
                              "Default axiom policy cannot be expanded by a command-line flag; extra trust needs external manual policy."],
              "allowed_axioms": sorted(ALLOWED_AXIOMS), "requested_declarations": names,
              "project": str(project), "source": str(source), "commands": [], "errors": []}
    temp_path = None
    initial = snapshot(project, source)
    report["before"] = initial
    try:
        if not names or any(not NAME.fullmatch(n) or n.startswith("_root_.") for n in names):
            raise ValueError("At least one conservative qualified declaration name is required; omit _root_.")
        if len(names) != len(set(names)):
            raise ValueError("Duplicate declaration names are not allowed")
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("Timeout must be finite and positive")
        if not source.is_file() or source.suffix != ".lean" or not source.is_relative_to(project):
            raise ValueError("Assigned file must be an existing .lean source inside the project")
        expected_version = validate_project(project)
        installed = shutil.which(lake)
        if not installed:
            raise ValueError(f"Lake executable is unavailable: {lake}")
        lake_path = Path(installed).resolve()
        lean_path = lake_path.with_name("lean")
        if (lake_path.name == "elan" or not lean_path.is_file()
                or os.path.samefile(lake_path, lean_path)):
            raise ValueError("Use an already installed direct Lake binary with sibling lean, not an elan shim")
        report["toolchain_binaries"] = {"lake": file_record(lake_path), "lean": file_record(lean_path)}
        for argv in ([str(lake_path), "--version"], [str(lean_path), "--version"]):
            result = run_command(argv, project, timeout)
            report["commands"].append(result)
            if not succeeded(result):
                raise ValueError("Toolchain version command failed")
        lean_version = report["commands"][-1]["stdout"]
        if not re.search(r"\bLean \(version " + re.escape(expected_version) + r"(?:,|\s|\))", lean_version):
            raise ValueError("Installed Lean version does not match the pinned release or has unrecognized version output")
        source_bytes = source.read_bytes()
        if digest(source_bytes) != initial["source"].get("sha256"):
            raise ValueError("Assigned source changed before compilation")
        token = uuid.uuid4().hex
        audit_bytes = source_bytes + append_commands(names, token).encode()
        with tempfile.NamedTemporaryFile(prefix="LeanAudit_", suffix=".lean", dir=source.parent, delete=False) as handle:
            temp_path = Path(handle.name)
            handle.write(audit_bytes)
        report["audit_source"] = {"temporary_path": str(temp_path), "sha256": digest(audit_bytes),
                                  "retained_path": str(output / "audited_source.lean"), "marker_token": token}
        (output / "audited_source.lean").write_bytes(audit_bytes)
        result = run_command([str(lake_path), "--no-build", "--no-cache", "env", str(lean_path),
                              str(temp_path)], project, timeout)
        report["commands"].append(result)
        if not succeeded(result):
            report["errors"].append("Lean elaboration/audit command failed or timed out")
        report["declarations"] = parse_evidence(result["stdout"], names, token)
        if not all(item["evidence_passed"] for item in report["declarations"]):
            report["errors"].append("One or more named declaration audits failed")
        if temp_path.read_bytes() != audit_bytes:
            report["errors"].append("Temporary audited source changed during compilation")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        report["errors"].append(str(exc))
    finally:
        if temp_path is not None:
            try:
                temp_path.unlink(missing_ok=True)
            except OSError as exc:
                report["errors"].append(f"Temporary source cleanup failed: {exc}")
        report["after"] = snapshot(project, source)
        report["inputs_unchanged"] = initial == report["after"]
        if not report["inputs_unchanged"]:
            report["errors"].append("Source or project metadata changed across the run")
        report["formal_evidence_passed"] = (not report["errors"] and bool(report.get("declarations"))
                                            and all(d["evidence_passed"] for d in report["declarations"]))
        (output / "audit.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--file", required=True, type=Path)
    parser.add_argument("--declaration", required=True, action="append")
    parser.add_argument("--output", required=True, type=Path, help="New evidence directory; must not exist")
    parser.add_argument("--lake", default="lake", help="Installed direct Lake executable")
    parser.add_argument("--timeout", type=float, default=60, help="Seconds per subprocess")
    args = parser.parse_args(argv)
    project = args.project.resolve()
    source = (project / args.file).resolve()
    try:
        report = collect(project, source, args.declaration, args.output.absolute(), args.lake, args.timeout)
    except OSError as exc:
        parser.exit(2, f"Cannot create evidence output: {exc}\n")
    print(json.dumps({"audit": str(args.output.absolute() / "audit.json"),
                      "formal_evidence_passed": report["formal_evidence_passed"],
                      "theorem_alignment": "not_assessed", "acceptance": "not_assessed"}))
    return 0 if report["formal_evidence_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
