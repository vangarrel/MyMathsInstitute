#!/usr/bin/env python3
"""Generate a deterministic prompt file for a subagent role inside the current loop."""
from __future__ import annotations

import argparse
from pathlib import Path

from _common import active_contract_text, ensure_dir, find_loop_dir, read_json, utc_now, write_text

ROLE_ALIASES = {
    "reference": "reference-explorer",
    "critic": "critic-reviewer",
    "math": "mathematician",
    "stats": "measurement-statistician",
    "resources": "resource-resolver",
    "archive": "reproducibility-archivist",
}


def role_spec_path(role: str) -> Path | None:
    base = Path(__file__).resolve().parents[1] / "references" / "agents"
    p = base / f"{role}.md"
    return p if p.exists() else None


def main() -> int:
    ap = argparse.ArgumentParser(description="Create traces/loop_*/agents/prompts/<role>.md with a fillable, trace-bound request.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--loop", default="latest")
    ap.add_argument("--role", required=True)
    ap.add_argument("--question", required=True, help="Exact question the subagent must answer.")
    ap.add_argument("--target", default="current loop artifacts")
    ap.add_argument("--output", default="append-only findings, blockers, PASS only if justified")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    loop_dir = find_loop_dir(root, args.loop)
    role = ROLE_ALIASES.get(args.role, args.role)
    manifest = read_json(loop_dir / "manifest.json", {})
    spec = ""
    spec_path = role_spec_path(role)
    if spec_path:
        spec = spec_path.read_text(encoding="utf-8")
    prompt = f"""# Subagent Prompt: {role}

Created UTC: {utc_now()}
Loop: {loop_dir.name}
Target: {args.target}

## Active contract snapshot

```yaml
{active_contract_text(root)}
```

## Current loop manifest summary

- Title: {manifest.get('title')}
- Target condition: {manifest.get('target_condition')}
- Hypothesis: {manifest.get('hypothesis')}
- Run scale: {manifest.get('run_scale')}
- Full-run required: {manifest.get('full_run_required')}

## Exact question

{args.question}

## Required output

{args.output}

Return findings that can be copied into `{loop_dir.name}/agents/` or the relevant loop ledger. Do not rewrite older loop records. Use blocker findings or `PASS`; praise-only output does not count.

## Role specification

{spec if spec else 'No local role spec found. Use the parent loop-goal contract and answer narrowly.'}
"""
    out_dir = loop_dir / "agents" / "prompts"
    ensure_dir(out_dir)
    out = out_dir / f"{role}.md"
    write_text(out, prompt, overwrite=True)
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
