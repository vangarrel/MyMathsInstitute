#!/usr/bin/env python3
"""Validate the ProofCouncil skill bundle and enforce the no-provider-API rule."""

from __future__ import annotations

import argparse
import ast
import re
import sys
import tomllib
from pathlib import Path

BANNED_IMPORT_ROOTS = {
    "openai",
    "anthropic",
    "google.generativeai",
    "requests",
    "httpx",
    "aiohttp",
    "urllib",
    "http.client",
    "socket",
    "ftplib",
}
EXTRANEOUS_NAMES = {
    "README.md",
    "INSTALLATION_GUIDE.md",
    "QUICK_REFERENCE.md",
    "CHANGELOG.md",
}
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def parse_frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise ValueError("SKILL.md frontmatter is not closed") from exc
    data: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip():
            continue
        if ":" not in line:
            raise ValueError(f"invalid frontmatter line: {line}")
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip()
    return data


def imported_roots(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    roots: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            roots.add(node.module)
    return roots


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "skill_dir",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[1],
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    skill_dir = args.skill_dir.resolve()
    errors: list[str] = []

    skill_md = skill_dir / "SKILL.md"
    try:
        frontmatter = parse_frontmatter(skill_md)
    except (OSError, ValueError) as exc:
        errors.append(str(exc))
        frontmatter = {}

    if set(frontmatter) != {"name", "description"}:
        errors.append("SKILL.md frontmatter must contain exactly name and description")
    name = frontmatter.get("name", "")
    if not NAME_RE.fullmatch(name):
        errors.append("skill name must use lowercase letters, digits, and hyphens")
    if name and skill_dir.name != name:
        errors.append(f"skill folder {skill_dir.name!r} must match name {name!r}")
    if len(frontmatter.get("description", "")) < 40:
        errors.append("skill description is too short to trigger reliably")
    if skill_md.is_file() and len(skill_md.read_text(encoding="utf-8").splitlines()) > 500:
        errors.append("SKILL.md exceeds 500 lines; move detail into references")

    for extra in EXTRANEOUS_NAMES:
        if (skill_dir / extra).exists():
            errors.append(f"extraneous skill file present: {extra}")

    openai_yaml = skill_dir / "agents" / "openai.yaml"
    if not openai_yaml.is_file():
        errors.append("missing agents/openai.yaml")
    elif "$proof-council" not in openai_yaml.read_text(encoding="utf-8"):
        errors.append("agents/openai.yaml default_prompt must mention $proof-council")

    agent_dir = skill_dir / "assets" / "codex-agents"
    for path in sorted(agent_dir.glob("*.toml")):
        try:
            with path.open("rb") as handle:
                data = tomllib.load(handle)
        except (OSError, tomllib.TOMLDecodeError) as exc:
            errors.append(f"invalid TOML {path.name}: {exc}")
            continue
        for required in ("name", "description", "developer_instructions"):
            if not data.get(required):
                errors.append(f"{path.name} missing {required}")

    for script in sorted((skill_dir / "scripts").glob("*.py")):
        try:
            imports = imported_roots(script)
        except (OSError, SyntaxError) as exc:
            errors.append(f"cannot parse {script.name}: {exc}")
            continue
        for imported in imports:
            if any(imported == banned or imported.startswith(banned + ".") for banned in BANNED_IMPORT_ROOTS):
                errors.append(f"provider/network client import prohibited in {script.name}: {imported}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"valid skill: {skill_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
