#!/usr/bin/env python3
"""Integer sequences in a dataset -> OEIS lookups -> operator/closed-form suggestions.

    python sequence_lookup.py data.csv --value c0k --order k [--group poly_id] [--min-terms 6] [--offline]
    python sequence_lookup.py --terms 1,2,6,20,70,252
    python sequence_lookup.py --id A000984

For each group, the values sorted by --order are checked for integrality (within
1e-9) and, if integral, looked up on OEIS (JSON API) when the network allows.
Offline (or --offline) it prints the terms in query form and the WebSearch /
WebFetch steps for fetch-tool mode. Hits print the sequence name and the FORMULA
lines: those are the operator suggestions (binomial, factorial, harmonic numbers,
hypergeometric terms) and the papers (REFERENCES/LINKS) to add to the literature.
Stdlib only.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import urllib.parse
import urllib.request
from collections import defaultdict

OEIS = "https://oeis.org/search?q={q}&fmt=json"
UA = "math-vocabulary/1.0 (sequence lookup)"


def fetch_json(url: str, timeout: float = 15.0):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        return json.loads(resp.read().decode("utf-8"))


def lookup(terms: list[int], offline: bool) -> None:
    q = ",".join(str(t) for t in terms)
    print(f"\nsequence: {q}")
    if offline:
        print(f"  offline: search  https://oeis.org/search?q={urllib.parse.quote(q)}  — or WebSearch 'site:oeis.org {q}'"
              " then WebFetch the A-page for its FORMULA lines")
        return
    try:
        data = fetch_json(OEIS.format(q=urllib.parse.quote(q)))
    except Exception as exc:  # noqa: BLE001
        print(f"  OEIS unreachable ({type(exc).__name__}); use the offline instructions above (--offline)")
        return
    results = data if isinstance(data, list) else (data or {}).get("results") or []
    if not results:
        print("  no OEIS match (try fewer leading terms, or divide out a common factor)")
        return
    for r in results[:3]:
        print(f"  A{int(r['number']):06d}: {r.get('name', '')}")
        for line in (r.get("formula") or [])[:6]:
            print(f"     formula: {line}")
        for line in (r.get("reference") or [])[:3]:
            print(f"     ref: {line}")


def by_id(aid: str, offline: bool) -> None:
    if offline:
        print(f"WebFetch https://oeis.org/{aid} and ask for name, terms, FORMULA and REFERENCES lines")
        return
    try:
        data = fetch_json(OEIS.format(q=f"id:{aid}"))
    except Exception as exc:  # noqa: BLE001
        print(f"OEIS unreachable ({type(exc).__name__}); WebFetch https://oeis.org/{aid} instead")
        return
    results = data if isinstance(data, list) else (data or {}).get("results") or []
    for r in results[:1]:
        print(f"{aid}: {r.get('name', '')}\n  data: {r.get('data', '')[:120]}")
        for line in (r.get("formula") or [])[:10]:
            print(f"  formula: {line}")
        for line in (r.get("reference") or [])[:5]:
            print(f"  ref: {line}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--value")
    ap.add_argument("--order")
    ap.add_argument("--group", action="append", default=[])
    ap.add_argument("--min-terms", type=int, default=6)
    ap.add_argument("--terms", help="comma-separated integers")
    ap.add_argument("--id", help="OEIS A-number")
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args()
    if args.id:
        by_id(args.id, args.offline)
        return
    if args.terms:
        lookup([int(t) for t in args.terms.split(",")], args.offline)
        return
    if not (args.csv and args.value):
        ap.error("give a CSV with --value (and --order/--group), or --terms, or --id")
    groups: dict[tuple, list[tuple[float, float]]] = defaultdict(list)
    with open(args.csv, newline="") as fh:
        for row in csv.DictReader(fh):
            key = tuple(row[g] for g in args.group)
            order = float(row[args.order]) if args.order else len(groups[key])
            groups[key].append((order, float(row[args.value])))
    for key, vals in groups.items():
        vals.sort()
        nums = [v for _, v in vals]
        if len(nums) < args.min_terms:
            continue
        if not all(abs(v - round(v)) < 1e-9 for v in nums):
            print(f"\ngroup {key}: not integral (max deviation {max(abs(v - round(v)) for v in nums):.2e}); "
                  f"try a rescaled column (e.g. k*value, value/2)")
            continue
        print(f"\ngroup {key}:", end="")
        lookup([int(round(v)) for v in nums], args.offline)


if __name__ == "__main__":
    main()
