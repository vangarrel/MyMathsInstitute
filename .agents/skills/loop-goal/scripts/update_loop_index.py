#!/usr/bin/env python3
"""Regenerate records/index.html from trace manifest and metrics JSON files."""
from __future__ import annotations

import argparse
from pathlib import Path
from _common import update_html_index


def main() -> int:
    ap = argparse.ArgumentParser(description="Update autoresearch HTML index.")
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    path = update_html_index(Path(args.root).resolve())
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
