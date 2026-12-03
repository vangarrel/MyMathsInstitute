#!/usr/bin/env python3
"""Compile one standalone TeX artifact and emit a machine-readable result."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from _common import DiscoveryProofsError, compile_tex_file


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tex_file", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--timeout", type=int, default=240)
    parser.add_argument("--clean-aux", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        result = compile_tex_file(
            args.tex_file,
            output_dir=args.output_dir,
            timeout=args.timeout,
            clean_aux=args.clean_aux,
        )
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
