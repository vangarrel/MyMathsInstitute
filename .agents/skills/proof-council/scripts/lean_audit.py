#!/usr/bin/env python3
"""Compatibility entry point for the shared Lean evidence collector.

The maintained implementation belongs to the sibling discover-prove-math skill.
This module preserves the historical CLI and collect API without a second copy
of the compiler-output parser or axiom policy. Install the two skills together
for native formal-evidence gates; non-formal council work does not load it.
"""
from __future__ import annotations

from functools import lru_cache
import importlib.util
from pathlib import Path
import sys


@lru_cache(maxsize=1)
def _implementation():
    path = Path(__file__).resolve().parents[2] / "discover-prove-math/scripts/lean_audit.py"
    if not path.is_file():
        raise FileNotFoundError(
            "Shared Lean audit helper is missing. Install discover-prove-math "
            "beside proof-council, or perform the documented manual checks; "
            "no mechanical pass has been recorded.")
    spec = importlib.util.spec_from_file_location("_shared_math_lean_audit", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def collect(*args, **kwargs):
    return _implementation().collect(*args, **kwargs)


def __getattr__(name):
    if name.startswith("__"):
        raise AttributeError(name)
    return getattr(_implementation(), name)


def main(argv=None):
    try:
        return _implementation().main(argv)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
