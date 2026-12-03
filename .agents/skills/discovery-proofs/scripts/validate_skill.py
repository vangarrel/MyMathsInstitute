#!/usr/bin/env python3
"""Validate the discovery-proofs skill bundle and its no-provider-API contract."""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

BANNED_PROVIDER_ROOTS = {
    "openai",
    "anthropic",
    "cohere",
    "mistralai",
    "litellm",
    "google.generativeai",
    "google.genai",
}
NETWORK_ROOTS = {"requests", "httpx", "aiohttp", "urllib", "http.client", "socket", "ftplib"}
NETWORK_ALLOWED_SCRIPTS = {"fetch_arxiv_source.py"}
EXTRANEOUS = {".DS_Store", "__MACOSX"}
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LOCAL_LINK_RE = re.compile(r"\[[^\]]*\]\((?!https?://|mailto:|#)([^)]+)\)")
REQUIRED_NAMED = {
    "dp_hilbert",
    "dp_noether",
    "dp_grothendieck",
    "dp_zariski",
    "dp_serre",
    "dp_riemann",
    "dp_fourier",
    "dp_banach",
    "dp_nash",
    "dp_lax",
    "dp_gauss",
    "dp_ramanujan",
    "dp_erdos",
    "dp_kolmogorov",
    "dp_weyl",
    "dp_cartan",
    "dp_turing",
}
REQUIRED_SCRIPTS = {
    "_common.py",
    "init_problem.py",
    "start_round.py",
    "round_proposal.py",
    "review_round.py",
    "close_round.py",
    "round_compaction.py",
    "update_goal.py",
    "cross_pollination.py",
    "approach_registry.py",
    "statement_registry.py",
    "fetch_arxiv_source.py",
    "new_proof_capsule.py",
    "freeze_proof.py",
    "compile_tex.py",
    "validate_round.py",
    "promote_outputs.py",
    "maintain_root_synthesis.py",
    "new_programme_synthesis.py",
    "freeze_programme_synthesis.py",
    "validate_programme_synthesis.py",
    "promote_programme_synthesis.py",
    "build_output_index.py",
    "install_project_agents.py",
    "validate_skill.py",
    "self_test.py",
}
REQUIRED_TEMPLATES = {
    "PROBLEM_CONTRACT.md",
    "notation.tex",
    "proof_capsule.tex",
    "critic_report.tex",
    "fresh_report.tex",
    "discovery_report.tex",
    "conjecture_report.tex",
    "synthesis_report.tex",
    "progress_index.tex",
    "references.bib",
    "frontier.md",
    "GOAL.md",
    "round-evaluations.md",
    "literature_report.md",
    "root_synthesis.tex",
    "round_proposal.json",
    "checkpoint_review.json",
    "programme_critic_report.tex",
    "programme_fresh_report.tex",
}
REQUIRED_REFERENCES = {
    "architecture.md",
    "round-orchestration.md",
    "portfolio-protocol.md",
    "statement-contract.md",
    "proof-critique-protocol.md",
    "literature-protocol.md",
    "agent-roster.md",
    "formal-compute-protocol.md",
    "output-contract.md",
    "setup.md",
    "design-lineage.md",
    "round-selection-protocol.md",
    "goal-update-protocol.md",
    "discovery-protocol.md",
    "programme-synthesis-protocol.md",
}
REQUIRED_SCHEMAS = {
    "approach-registry.schema.json",
    "statement-registry.schema.json",
    "decisions.schema.json",
    "verdict.schema.json",
    "round-proposals.schema.json",
    "checkpoint-review.schema.json",
    "cross-pollination.schema.json",
    "goal-history.schema.json",
    "programme-synthesis-verdict.schema.json",
    "proof-coverage.schema.json",
    "round-evaluations.schema.json",
    "root-synthesis-inputs.schema.json",
}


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


def imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
    return modules


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "skill_dir", nargs="?", type=Path, default=Path(__file__).resolve().parents[1]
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
        errors.append(f"skill folder {skill_dir.name!r} does not match frontmatter name {name!r}")
    if len(frontmatter.get("description", "")) < 60:
        errors.append("skill description is too short to trigger reliably")
    if skill_md.is_file():
        lines = skill_md.read_text(encoding="utf-8").splitlines()
        if len(lines) > 500:
            errors.append("SKILL.md exceeds 500 lines; move detail into references")
        body = "\n".join(lines)
        for match in LOCAL_LINK_RE.finditer(body):
            target = match.group(1).split("#", 1)[0]
            if target and not (skill_dir / target).exists():
                errors.append(f"broken local link in SKILL.md: {target}")

    for path in skill_dir.rglob("*"):
        root_extraneous = path.parent == skill_dir and path.name in {"README.md", "CHANGELOG.md"}
        if path.name in EXTRANEOUS or root_extraneous or path.suffix == ".pyc" or "__pycache__" in path.parts:
            errors.append(f"extraneous generated file in bundle: {path.relative_to(skill_dir)}")

    openai_yaml = skill_dir / "agents" / "openai.yaml"
    if not openai_yaml.is_file():
        errors.append("missing agents/openai.yaml")
    else:
        yaml_text = openai_yaml.read_text(encoding="utf-8")
        if "$discovery-proofs" not in yaml_text:
            errors.append("agents/openai.yaml default_prompt must mention $discovery-proofs")
        if "allow_implicit_invocation: false" not in yaml_text:
            errors.append("agents/openai.yaml must disable implicit invocation")

    agent_dir = skill_dir / "assets" / "codex-agents"
    names: set[str] = set()
    models: set[str] = set()
    inherited_agents = 0
    for path in sorted(agent_dir.glob("*.toml")):
        try:
            with path.open("rb") as handle:
                data = tomllib.load(handle)
        except (OSError, tomllib.TOMLDecodeError) as exc:
            errors.append(f"invalid agent TOML {path.name}: {exc}")
            continue
        for field in ("name", "description", "developer_instructions"):
            if not data.get(field):
                errors.append(f"{path.name} missing {field}")
        agent_name = data.get("name")
        if agent_name in names:
            errors.append(f"duplicate agent name: {agent_name}")
        names.add(agent_name)
        if "model" not in data:
            inherited_agents += 1
        elif isinstance(data["model"], str) and data["model"].strip():
            models.add(data["model"])
        else:
            errors.append(f"{path.name} model override must be a nonempty string")
        if "model_reasoning_effort" in data and (
            not isinstance(data["model_reasoning_effort"], str)
            or not data["model_reasoning_effort"].strip()
        ):
            errors.append(f"{path.name} reasoning override must be a nonempty string")
        if agent_name in REQUIRED_NAMED:
            instructions = str(data.get("developer_instructions", ""))
            if "routing mnemonic" not in instructions:
                errors.append(f"named agent {agent_name} lacks non-imitation disclaimer")
    missing_named = sorted(REQUIRED_NAMED - names)
    if missing_named:
        errors.append(f"missing bundled role templates: {missing_named}")
    # Model and reasoning overrides are optional; omitted fields inherit the host.
    # Validate structure and referenced resources, not model brands or role counts.

    scripts = {path.name for path in (skill_dir / "scripts").glob("*.py")}
    missing_scripts = sorted(REQUIRED_SCRIPTS - scripts)
    if missing_scripts:
        errors.append(f"missing scripts: {missing_scripts}")
    for path in sorted((skill_dir / "scripts").glob("*.py")):
        try:
            modules = imported_modules(path)
        except (OSError, SyntaxError) as exc:
            errors.append(f"cannot parse {path.name}: {exc}")
            continue
        for module in modules:
            if any(module == root or module.startswith(root + ".") for root in BANNED_PROVIDER_ROOTS):
                errors.append(f"provider API import prohibited in {path.name}: {module}")
            if path.name not in NETWORK_ALLOWED_SCRIPTS and any(
                module == root or module.startswith(root + ".") for root in NETWORK_ROOTS
            ):
                errors.append(f"network import allowed only in arXiv source fetcher: {path.name}: {module}")
        if path.name != "validate_skill.py":
            text = path.read_text(encoding="utf-8", errors="replace").lower()
            for forbidden in ("codex exec", "claude -p", "gemini cli", "openai.api", "anthropic.api"):
                if forbidden in text:
                    errors.append(f"external model invocation prohibited in {path.name}: {forbidden}")

    templates = {path.name for path in (skill_dir / "assets" / "templates").iterdir() if path.is_file()}
    missing_templates = sorted(REQUIRED_TEMPLATES - templates)
    if missing_templates:
        errors.append(f"missing templates: {missing_templates}")
    references = {path.name for path in (skill_dir / "references").iterdir() if path.is_file()}
    missing_references = sorted(REQUIRED_REFERENCES - references)
    if missing_references:
        errors.append(f"missing references: {missing_references}")

    schema_dir = skill_dir / "assets" / "schemas"
    schema_files = sorted(schema_dir.glob("*.json"))
    schema_names = {path.name for path in schema_files}
    missing_schemas = sorted(REQUIRED_SCHEMAS - schema_names)
    if missing_schemas:
        errors.append(f"missing schemas: {missing_schemas}")
    for path in schema_files:
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"invalid JSON schema {path.name}: {exc}")

    eval_csv = skill_dir / "evals" / "discovery-proofs.prompts.csv"
    if not eval_csv.is_file():
        errors.append("missing eval prompt suite")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(
        json.dumps(
            {
                "valid": True,
                "skill": str(skill_dir),
                "agents": len(names),
                "models": sorted(models),
                "inherited_agents": inherited_agents,
                "scripts": len(scripts),
                "schemas": len(schema_files),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
