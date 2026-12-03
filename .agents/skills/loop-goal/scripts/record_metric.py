#!/usr/bin/env python3
"""Append a direct or guardrail metric to a loop metrics.json."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from _common import find_loop_dir, read_json, utc_now, write_json


def parse_value(text: str | None) -> Any:
    if text is None:
        return None
    try:
        return json.loads(text)
    except Exception:
        return text


def main() -> int:
    ap = argparse.ArgumentParser(description="Append metric evidence to traces/loop_NNNN_*/metrics.json.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--loop", default="latest")
    ap.add_argument("--kind", default="direct", choices=["direct", "guardrail"])
    ap.add_argument("--name", required=True)
    ap.add_argument("--direction", default="pass_fail", choices=["maximize", "minimize", "target", "pass_fail", "equivalence", "non_inferiority"])
    ap.add_argument("--unit", default="")
    ap.add_argument("--baseline", default=None)
    ap.add_argument("--target", default=None)
    ap.add_argument("--observed", required=True)
    ap.add_argument("--denominator", default=None)
    ap.add_argument("--uncertainty", default=None)
    ap.add_argument("--data-source", required=True)
    ap.add_argument("--command", default="")
    ap.add_argument("--passed", required=True, choices=["true", "false"])
    ap.add_argument("--notes", default="")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    loop_dir = find_loop_dir(root, args.loop)
    path = loop_dir / "metrics.json"
    metrics = read_json(path, {})
    key = "direct_metrics" if args.kind == "direct" else "guardrail_metrics"
    metrics.setdefault(key, [])
    metrics[key].append({
        "name": args.name,
        "direction": args.direction,
        "unit": args.unit,
        "baseline": parse_value(args.baseline),
        "target": parse_value(args.target),
        "observed": parse_value(args.observed),
        "denominator": parse_value(args.denominator),
        "uncertainty": parse_value(args.uncertainty),
        "data_source": args.data_source,
        "command": args.command,
        "passed": args.passed == "true",
        "recorded_at_utc": utc_now(),
        "notes": args.notes,
    })
    write_json(path, metrics)
    print(f"Recorded {args.kind} metric in {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
