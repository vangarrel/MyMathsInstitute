#!/usr/bin/env python3
"""Append a claim-to-evidence row to evidence_ledger.csv."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

from _common import EVIDENCE_HEADER, find_loop_dir, write_evidence_header


def main() -> int:
    ap = argparse.ArgumentParser(description="Append evidence to a loop evidence ledger.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--loop", default="latest")
    ap.add_argument("--claim-id", required=True)
    ap.add_argument("--claim", required=True)
    ap.add_argument("--evidence-type", required=True, help="metric, command, dataset, citation, protocol, review, proof, instrument, figure, etc.")
    ap.add_argument("--source", required=True)
    ap.add_argument("--command-or-method", default="")
    ap.add_argument("--result", required=True)
    ap.add_argument("--directness", default="direct", choices=["direct", "proxy", "citation", "expert_review", "inferred"])
    ap.add_argument("--status", default="supported", choices=["supported", "unsupported", "superseded", "rejected", "pending", "pass", "fail", "accepted"])
    ap.add_argument("--supersedes", default="")
    ap.add_argument("--notes", default="")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    loop_dir = find_loop_dir(root, args.loop)
    path = loop_dir / "evidence_ledger.csv"
    write_evidence_header(path)
    loop_no = str((loop_dir.name.split("_")[1] if "_" in loop_dir.name else ""))
    row = {
        "loop": loop_no,
        "claim_id": args.claim_id,
        "claim": args.claim,
        "evidence_type": args.evidence_type,
        "source": args.source,
        "command_or_method": args.command_or_method,
        "result": args.result,
        "directness": args.directness,
        "status": args.status,
        "supersedes": args.supersedes,
        "notes": args.notes,
    }
    with path.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=EVIDENCE_HEADER)
        writer.writerow(row)
    print(f"Recorded evidence in {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
