"""Conservative metric gates for accepting local progress, not goal completion."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


def contract_guardrails(path: Path) -> list[str]:
    """Read the flat string-list format emitted by write_simple_yaml.

    Do not silently ignore an unrecognized guardrail declaration. This is a
    deliberately narrow reader, not a general YAML parser.
    """
    lines = path.read_text(encoding="utf-8").splitlines()
    sections = [i for i, line in enumerate(lines) if re.match(r"^guardrail_metrics\s*:", line)]
    if not sections:
        return []
    if len(sections) != 1:
        raise ValueError("duplicate guardrail_metrics sections in frozen contract")
    start = sections[0]
    tail = lines[start].split(":", 1)[1].strip()
    if tail:
        try:
            values = json.loads(tail)
        except json.JSONDecodeError as exc:
            raise ValueError("contract guardrail_metrics must be a flat string list") from exc
        if not isinstance(values, list) or not all(isinstance(v, str) and v.strip() for v in values):
            raise ValueError("contract guardrail_metrics must be a flat string list")
        return values
    values = []
    for line in lines[start + 1:]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace() and not line.startswith("- "):
            break
        text = line.strip()
        if text == "[]" and not values:
            continue
        if not text.startswith("- "):
            raise ValueError("contract guardrail_metrics must be a flat string list")
        value = text[2:].strip()
        if value.startswith('"'):
            try:
                value = json.loads(value)
            except json.JSONDecodeError as exc:
                raise ValueError("invalid quoted contract guardrail") from exc
        elif value.startswith("'") and value.endswith("'"):
            value = value[1:-1].replace("''", "'")
        elif not value or value[0] in "[{&*!|>" or ": " in value:
            raise ValueError("contract guardrail_metrics must contain plain or quoted strings")
        if not isinstance(value, str) or not value.strip():
            raise ValueError("contract guardrail name must be nonempty")
        values.append(value)
    return values


def metric_acceptance_errors(metrics: dict[str, Any], required_guardrails: list[str]) -> list[str]:
    errors = []
    groups = {}
    for key in ("direct_metrics", "metrics", "guardrail_metrics", "guardrails"):
        entries = metrics.get(key, [])
        if not isinstance(entries, list) or not all(isinstance(item, dict) for item in entries):
            errors.append(f"{key} must be a list of metric records")
            entries = []
        groups[key] = entries
    direct = groups["direct_metrics"] + groups["metrics"]
    guards = groups["guardrail_metrics"] + groups["guardrails"]
    if not any(item.get("passed") is True for item in direct):
        errors.append("accepted progress requires at least one passed direct metric")
    for guard in guards:
        if guard.get("passed") is not True:
            errors.append(f"guardrail {guard.get('name', '<unnamed>')} has not passed")
    recorded = {guard.get("name") for guard in guards if isinstance(guard.get("name"), str)}
    for name in required_guardrails:
        if name not in recorded:
            errors.append(f"contract guardrail {name} has no recorded result")
    return errors
