"""Check the kit's entry points and run its offline mathematical examples."""

import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
PROJECT_SKILLS = ROOT / ".agents" / "skills"
OPTIONAL_SKILLS = ROOT / "optional-skills"
EGM = ROOT / "third_party" / "egm"
TEMPLATE = ROOT / "prompts" / "agentic-maths-research-template.md"
BRIEF = ROOT / "prompts" / "research-brief.md"
STEERING = ROOT / "prompts" / "steering.md"
OPENING = ["labyrinth-exploration", "moonshot-math-research", "discover-hidden-math-structure"]


def check_entry(path):
    if not path.is_file():
        raise ValueError(f"Missing skill: {path.relative_to(ROOT)}")
    parts = path.read_text(encoding="utf-8").split("---\n", 2)
    if len(parts) != 3 or parts[0] or not parts[2].strip():
        raise ValueError(f"Incomplete skill: {path.relative_to(ROOT)}")
    header = parts[1].splitlines()
    if f"name: {path.parent.name}" not in header or not any(
        line.startswith("description: ") and line[13:].strip() for line in header
    ):
        raise ValueError(f"Check skill metadata: {path.relative_to(ROOT)}")


def check_local_links(documents):
    """Check literal relative Markdown link destinations in the reader-facing material."""
    for doc in documents:
        source = doc.read_text(encoding="utf-8")
        # Examples of Markdown inside fenced code blocks are not navigation.
        prose = re.sub(r"^```[^\n]*\n.*?^```[ \t]*$", "", source, flags=re.M | re.S)
        for match in re.finditer(r"\[[^\]\n]*\]\(([^)\s]+)\)", prose):
            link = urlsplit(match[1])
            if link.scheme or link.netloc or not link.path:
                continue
            target = doc.parent / unquote(link.path)
            if not target.exists():
                raise ValueError(f"{doc.relative_to(ROOT)} links to missing {link.path}")


def check_opening(path, source):
    """Check the first sequence of opening skills, allowing later references."""
    names = re.findall(r"`([a-z][a-z-]+)`", source)
    opening = [name for name in names if name in OPENING][:len(OPENING)]
    if opening != OPENING:
        raise ValueError(f"{path.name} must begin research with {', '.join(OPENING)} in order")


def main():
    template = TEMPLATE.read_text(encoding="utf-8")
    check_opening(TEMPLATE, template)
    check_opening(BRIEF, BRIEF.read_text(encoding="utf-8"))
    check_opening(STEERING, STEERING.read_text(encoding="utf-8"))
    print("Checked the opening skills in the template, brief and steering guide.", flush=True)
    names = sorted(set(re.findall(r"`((?:egm:)?[a-z]+(?:-[a-z]+)+)`", template)))
    if not names:
        raise ValueError("No skill references found in the research prompt")
    for name in names:
        directory = EGM / "skills" if name.startswith("egm:") else PROJECT_SKILLS
        check_entry(directory / name.split(":")[-1] / "SKILL.md")
    print(f"Resolved {len(names)} distinct skills named in the research prompt.", flush=True)

    entries = sorted(PROJECT_SKILLS.glob("*/SKILL.md")) + sorted(OPTIONAL_SKILLS.glob("*/SKILL.md"))
    for entry in entries:
        check_entry(entry)
    catalogue = (ROOT / "docs/skills.md").read_text(encoding="utf-8")
    for entry in entries:
        if entry.relative_to(ROOT).as_posix() not in catalogue:
            raise ValueError(f"Add {entry.parent.name} to the catalogue")
    marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
    plugin, = marketplace["plugins"]
    if plugin["name"] != "egm" or (ROOT / plugin["source"]["path"]).resolve() != EGM:
        raise ValueError("The local EGM marketplace must resolve to the bundled runtime")
    for path in ("agents/comprehension.md", "agents/implementation_readiness.md",
                 "agents/synthesizer.md", "docs/codex.md", "resources/execution_instructions.md",
                 "skills/egm-draft/references/design_doc.md", "LICENSE"):
        if not (EGM / path).is_file():
            raise ValueError(f"Missing EGM resource: {path}")
    guides = [ROOT / "AGENTS.md", ROOT / "README.md", ROOT / "THIRD_PARTY.md", *ROOT.glob("docs/*.md"),
              *ROOT.glob("prompts/*.md"), *ROOT.glob("examples/*/*.md"),
              *PROJECT_SKILLS.rglob("*.md"), *OPTIONAL_SKILLS.glob("*/SKILL.md")]
    check_local_links(guides)
    print(f"Checked {len(entries)} maths skill entries and local file links.", flush=True)

    subprocess.run([sys.executable, str(ROOT / "examples/plane-period/check.py")], check=True)
    labyrinth = PROJECT_SKILLS / "labyrinth-exploration"
    for name in ("plane-period", "equivariant-pushforward"):
        subprocess.run([sys.executable, str(labyrinth / "scripts/map.py"), "check",
                        str(labyrinth / "examples" / name / "map.json")], check=True)
    print("Both research maps passed their consistency checks.")


if __name__ == "__main__":
    main()
