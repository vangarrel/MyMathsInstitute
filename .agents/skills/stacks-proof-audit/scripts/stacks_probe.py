#!/usr/bin/env python3
"""Read-only project metadata and heuristic Stacks-tag lookup; never checks proofs."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys


def run(argv):
    return subprocess.run(argv, capture_output=True, text=True, timeout=30)


def file_record(path):
    if not path.is_file():
        return {"exists": False}
    data = path.read_bytes()
    return {"exists": True, "sha256": hashlib.sha256(data).hexdigest()}


def environment(repo):
    result = {
        "repo": str(repo),
        "runtime_paths": {name: shutil.which(name) for name in ("lean", "lake")},
        "git": {"available": bool(shutil.which("git")), "head": None, "dirty": None},
        "files": {},
        "locked_dependencies": [],
    }
    if result["git"]["available"]:
        head = run(["git", "-C", str(repo), "rev-parse", "--verify", "HEAD"])
        status = run(["git", "-C", str(repo), "status", "--porcelain", "--untracked-files=normal"])
        if head.returncode == 0:
            result["git"]["head"] = head.stdout.strip()
        if status.returncode == 0:
            result["git"]["dirty"] = bool(status.stdout.strip())
    for name in ("lean-toolchain", "lakefile.toml", "lakefile.lean", "lake-manifest.json", "formalization.yaml"):
        result["files"][name] = file_record(repo / name)
    toolchain = repo / "lean-toolchain"
    if toolchain.is_file():
        result["files"]["lean-toolchain"]["text"] = toolchain.read_text().strip()
    manifest = repo / "lake-manifest.json"
    if manifest.is_file():
        data = json.loads(manifest.read_text())
        if not isinstance(data, dict) or not isinstance(data.get("packages", []), list):
            raise ValueError("Unsupported manifest structure")
        for package in data.get("packages", []):
            if not isinstance(package, dict):
                raise ValueError("Unsupported package record")
            # Omit URLs, paths and configuration fields that could contain credentials.
            result["locked_dependencies"].append({
                key: package[key] for key in ("name", "rev", "inputRev") if key in package
            })
    formalization = repo / "formalization.yaml"
    if formalization.is_file():
        result["files"]["formalization.yaml"]["mentioned_commit_hashes"] = sorted(set(
            re.findall(r"\bcommit\s+([0-9a-fA-F]{40})\b", formalization.read_text())
        ))
    result["notes"] = [
        "Paths show executable availability, not functioning or matching Lean versions.",
        "No runtime, network, installation or build command was executed.",
        "File hashes identify these metadata files, not the entire source tree.",
    ]
    return result


def tag_candidates(repo, tag, limit):
    targets = [repo / name for name in ("StacksCore", "StacksFrontier", "Mathlib") if (repo / name).is_dir()]
    targets.extend(sorted(repo.glob("*.lean")))
    pattern = rf'\b(?:stacks|add_to_stacks)\s+(?:"{tag}"|{tag})(?:[^A-Za-z0-9_]|$)'
    matches = []
    backend = "rg" if shutil.which("rg") else "python"
    if targets and backend == "rg":
        proc = run(["rg", "--json", "--glob", "*.lean", "-e", pattern, "--", *map(str, targets)])
        if proc.returncode not in (0, 1):
            raise RuntimeError("rg could not complete the tag search")
        for line in proc.stdout.splitlines():
            event = json.loads(line)
            if event.get("type") == "match":
                data = event["data"]
                matches.append((Path(data["path"]["text"]), data["line_number"], data["lines"]["text"]))
    elif targets:
        regex = re.compile(pattern)
        for target in targets:
            files = sorted(target.rglob("*.lean")) if target.is_dir() else [target]
            for path in files:
                for number, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
                    if regex.search(line):
                        matches.append((path, number, line))
    candidates = []
    for path, number, line in sorted(matches, key=lambda match: (match[0].as_posix(), match[1]))[:limit]:
        relative = path.relative_to(repo)
        tier = relative.parts[0] if relative.parts[0] in ("StacksCore", "StacksFrontier", "Mathlib") else "project_root"
        candidates.append({"path": relative.as_posix(), "line": number, "snippet": line.rstrip("\r\n"), "tier": tier})
    return {
        "repo": str(repo), "tag": tag, "backend": backend,
        "candidate_count": len(matches), "truncated": len(matches) > limit,
        "candidates": candidates,
        "notes": [
            "Text search only: comments and strings may match; multiline registrations may be missed.",
            "Scope: StacksCore, StacksFrontier, Mathlib and top-level Lean files; dependency trees are excluded unless supplied as --repo.",
            "No matches do not establish that a tag lacks a formalization.",
            "Inspect the declaration, its full type, definitions, source version and tag clause before use.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("environment", "tag"):
        sub = commands.add_parser(command)
        sub.add_argument("--repo", required=True, type=Path)
        if command == "tag":
            sub.add_argument("tag")
            sub.add_argument("--limit", type=int, default=50)
    args = parser.parse_args()
    repo = args.repo.expanduser().resolve()
    if not repo.is_dir():
        parser.error("--repo must identify an existing directory")
    if args.command == "tag":
        if not re.fullmatch(r"[0-9A-Z]{4}", args.tag):
            parser.error("tag must contain exactly four uppercase letters or digits")
        if args.limit < 1:
            parser.error("--limit must be positive")
    try:
        result = environment(repo) if args.command == "environment" else tag_candidates(repo, args.tag, args.limit)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, subprocess.TimeoutExpired) as error:
        # Avoid echoing subprocess output or lockfile values into error messages.
        print(json.dumps({"error": type(error).__name__, "message": "Probe failed; inspect the local inputs.",
                          "retrieval_only": True, "compiled": False, "verification": "not_performed"}), file=sys.stderr)
        return 1
    result.update(retrieval_only=True, compiled=False, verification="not_performed")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
