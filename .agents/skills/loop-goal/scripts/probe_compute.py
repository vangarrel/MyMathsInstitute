#!/usr/bin/env python3
"""Record local compute profile and accelerator availability."""
from __future__ import annotations

import argparse
from pathlib import Path

from _common import default_compute_profile, find_loop_dir, write_json


def main() -> int:
    ap = argparse.ArgumentParser(description="Write compute profile for root records and optionally a loop.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--loop", default=None, help="loop number/folder/latest to also update loop compute_profile.json")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    profile = default_compute_profile(root)
    write_json(root / "records" / "COMPUTE_PROFILE.json", profile)
    if args.loop:
        loop_dir = find_loop_dir(root, args.loop)
        write_json(loop_dir / "compute_profile.json", profile)
    print(f"GPU available: {profile.get('gpu_available')}")
    print(root / "records" / "COMPUTE_PROFILE.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
