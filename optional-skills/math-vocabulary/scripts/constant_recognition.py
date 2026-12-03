#!/usr/bin/env python3
"""Recognise named constants in float data (mpmath identify + PSLQ) -> constant-column
and operator suggestions.

    python constant_recognition.py data.csv --columns b1,b2 [--ratios] [--digits 12]
    python constant_recognition.py --values 9.8696044010893586,1.2020569031595942

For each value (and, with --ratios, each pairwise ratio of the given columns per
row) it tries mpmath.identify against pi, pi^2, zeta(3), log 2, Euler gamma,
Catalan, sqrt 2, sqrt 3 and PSLQ integer relations among {x, 1, pi, pi^2, zeta(3),
log 2, gamma}. A recognised value is a *hypothesis*: record it with
sources: [data] and let the prover test it. --digits should be at most the
certified precision of the data; too many digits gives false negatives, too few
gives nonsense relations.
"""

from __future__ import annotations

import argparse
import csv
import sys

try:
    import mpmath as mp
except ImportError:  # pragma: no cover
    sys.exit("mpmath is required (pip install mpmath)")

BASIS = ["pi", "pi**2", "zeta(3)", "log(2)", "euler", "catalan", "sqrt(2)", "sqrt(3)"]


def recognise(x: float, digits: int) -> list[str]:
    mp.mp.dps = digits + 5
    out: list[str] = []
    v = mp.mpf(x)
    if v == 0:
        return ["0"]
    try:
        r = mp.identify(v, BASIS, tol=mp.mpf(10) ** (-digits))
        if r:
            out.append(f"identify: {r}")
    except Exception:  # noqa: BLE001
        pass
    try:
        vec = [v, mp.mpf(1), mp.pi, mp.pi ** 2, mp.zeta(3), mp.log(2), mp.euler]
        rel = mp.pslq(vec, tol=mp.mpf(10) ** (-digits), maxcoeff=10**4, maxsteps=10**4)
        if rel and rel[0] != 0:
            names = ["x", "1", "pi", "pi^2", "zeta(3)", "log2", "gamma"]
            terms = " + ".join(f"{c}*{n}" for c, n in zip(rel, names) if c)
            out.append(f"pslq: {terms} = 0")
    except Exception:  # noqa: BLE001
        pass
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--columns", help="comma-separated column names")
    ap.add_argument("--ratios", action="store_true", help="also test pairwise ratios of the columns per row")
    ap.add_argument("--values", help="comma-separated floats to test directly")
    ap.add_argument("--digits", type=int, default=12)
    ap.add_argument("--max-rows", type=int, default=50)
    args = ap.parse_args()
    if args.values:
        for s in args.values.split(","):
            x = float(s)
            print(f"{x!r}: {recognise(x, args.digits) or ['no match']}")
        return
    if not (args.csv and args.columns):
        ap.error("give a CSV with --columns, or --values")
    cols = args.columns.split(",")
    with open(args.csv, newline="") as fh:
        rows = list(csv.DictReader(fh))[: args.max_rows]
    for i, row in enumerate(rows):
        vals = {c: float(row[c]) for c in cols if row.get(c) not in (None, "")}
        for c, x in vals.items():
            hits = recognise(x, args.digits)
            if hits and hits != ["0"]:
                print(f"row {i} {c}={x!r}: {hits}")
        if args.ratios:
            names = list(vals)
            for a in names:
                for b in names:
                    if a < b and vals[b] != 0:
                        hits = recognise(vals[a] / vals[b], args.digits)
                        if hits and hits != ["0"]:
                            print(f"row {i} {a}/{b}={vals[a] / vals[b]!r}: {hits}")


if __name__ == "__main__":
    main()
