#!/usr/bin/env python3
"""Install ProofCouncil custom-agent templates into a project's .codex/agents directory."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    project_root = args.project_root.resolve()
    if not project_root.is_dir():
        print(f"error: project root is not a directory: {project_root}", file=sys.stderr)
        return 1

    skill_dir = Path(__file__).resolve().parents[1]
    source_dir = skill_dir / "assets" / "codex-agents"
    target_dir = project_root / ".codex" / "agents"
    target_dir.mkdir(parents=True, exist_ok=True)

    installed = 0
    skipped = 0
    for source in sorted(source_dir.glob("*.toml")):
        target = target_dir / source.name
        if target.exists() and not args.overwrite:
            print(f"skip existing: {target}")
            skipped += 1
            continue
        shutil.copy2(source, target)
        print(f"installed: {target}")
        installed += 1

    print(f"summary: installed={installed} skipped={skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
