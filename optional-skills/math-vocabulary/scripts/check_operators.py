#!/usr/bin/env python3
"""Verify that every operator in the manifest is something PySR can actually run.

Static checks always run (definition shape, builtin membership, Python halves
compile). The live check boots PySR's Julia (in a child process with a timeout),
runs the julia_preamble, evaluates each operator exactly as PySR would
(safe-version substitution for log/sqrt/acosh/^//) on a grid that includes 0,
negative integers, huge values, ±Inf and NaN, in Float64 and Float32, and
compares the Python half on the same grid (NaN must agree with NaN).

    python check_operators.py vocabulary.yaml [--all] [--timeout 900] [--json out.json]

Without a working pysr install the result is UNVERIFIED, never a silent pass.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vocab_common import (  # noqa: E402
    BUILTIN_BINARY, BUILTIN_UNARY, JULIA_DEF_RE, MATHWORLD_PREDICATES, SF_PREAMBLE, load_yaml,
    selected_items,
)

SAFE_MAP = {"log": "safe_log", "log2": "safe_log2", "log10": "safe_log10", "log1p": "safe_log1p",
            "sqrt": "safe_sqrt", "acosh": "safe_acosh", "asin": "safe_asin", "acos": "safe_acos",
            "atanh": "safe_atanh", "^": "safe_pow", "pow": "safe_pow", "/": "div", "+": "plus",
            "-": "sub", "*": "mult"}
GRID1 = [-1e6, -2.5, -2.0, -1.0, -0.5, 0.0, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 10.0, 60.0, 61.0, 1e6,
         float("inf"), float("-inf"), float("nan")]
GRID2 = [(-1.0, 2.0), (0.0, 0.0), (0.0, 1.0), (1.0, 0.0), (2.0, 3.0), (3.0, 2.0), (6.0, 3.0), (10.0, 0.5),
         (61.0, 30.0), (-2.0, 0.5), (1e6, 2.0), (float("inf"), 1.0), (float("nan"), 1.0), (2.0, float("nan"))]

HARNESS = r'''
import json, sys
spec = json.load(sys.stdin)
try:
    from pysr.julia_import import jl
except Exception as exc:
    print(json.dumps({"boot": False, "error": f"{type(exc).__name__}: {exc}"}))
    sys.exit(0)
jl.seval("""
function __mv_eval(f, args...)
    try
        r = f(args...)
        return string(typeof(r)) * "|" * string(Float64(r))
    catch e
        return "ERR|" * string(typeof(e))
    end
end
""")
out = {"boot": True, "julia": jl.seval("string(VERSION)"), "preamble": [], "ops": {}}
for stmt in spec["preamble"]:
    try:
        jl.seval(stmt)
        out["preamble"].append({"stmt": stmt, "ok": True})
    except Exception as exc:
        # fallback for the SpecialFunctions binding
        ok = False
        if "SpecialFunctions" in stmt:
            for alt in ["const SF = SymbolicRegression.OperatorsModule.SpecialFunctions",
                        "import SymbolicRegression; const SF = SymbolicRegression.OperatorsModule.SpecialFunctions"]:
                try:
                    jl.seval(alt); ok = True; break
                except Exception:
                    pass
        out["preamble"].append({"stmt": stmt, "ok": ok, "error": None if ok else f"{type(exc).__name__}: {exc}"})
def jlit(x):
    if x != x:
        return "NaN"
    if x == float("inf"):
        return "Inf"
    if x == float("-inf"):
        return "-Inf"
    return repr(float(x))
def ev(call, args, T):
    conv = "Float32" if T == 32 else "Float64"
    a = ", ".join(f"{conv}({jlit(x)})" for x in args)
    return jl.seval(f"__mv_eval({call}, {a})")
for op in spec["ops"]:
    rec = {"defined": False}
    try:
        f = jl.seval(op["expr"])          # defines the custom function, or resolves a builtin name
        rec["defined"] = bool(jl.seval("x -> x isa Function")(f))
    except Exception as exc:
        rec["error"] = f"{type(exc).__name__}: {exc}"
        out["ops"][op["id"]] = rec
        continue
    rec["values64"] = [ev(op["call"], args, 64) for args in op["grid"]]
    rec["values32"] = [ev(op["call"], args, 32) for args in op["grid"]]
    out["ops"][op["id"]] = rec
print(json.dumps(out))
'''


def julia_expr_for(it: dict) -> str | None:
    impl = it.get("implementation") or {}
    if impl.get("route") == "builtin":
        return SAFE_MAP.get(it["name"], it["name"])
    if impl.get("route") == "julia":
        return impl.get("julia")
    return None


def python_callable(it: dict):
    """Evaluate the python half exactly as mathworld-rl does: only `math` and `abs` in scope."""
    impl = it.get("implementation") or {}
    src = impl.get("python")
    if not src:
        return None
    try:
        return eval(src, {"__builtins__": {}, "math": math, "abs": abs})  # noqa: S307 — user's own manifest
    except Exception as exc:  # noqa: BLE001
        return exc


def same(a: float | None, b: float | None) -> bool:
    if a is None or b is None:
        return False
    if math.isnan(a) and math.isnan(b):
        return True
    if math.isinf(a) or math.isinf(b):
        return a == b
    return math.isclose(a, b, rel_tol=1e-7, abs_tol=1e-9)


def parse_val(s: str) -> tuple[str, float | None]:
    typ, _, val = s.partition("|")
    if typ == "ERR":
        return "ERR:" + val, None
    try:
        return typ, float(val)
    except ValueError:
        return typ, None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest")
    ap.add_argument("--all", action="store_true", help="check every operator, not just the active set")
    ap.add_argument("--timeout", type=float, default=900.0)
    ap.add_argument("--json", help="write the full result here")
    args = ap.parse_args()
    data = load_yaml(args.manifest)
    items = data["items"] if args.all else (selected_items(data) or selected_items(data, include_core_proposed=True))
    ops = [i for i in items if i.get("kind") in ("unary_operator", "binary_operator", "predicate")]
    if not ops:
        print("no operators in the active set")
        return

    results: dict[str, dict] = {}
    spec_ops, preamble = [], []
    for it in ops:
        r: dict = {"name": it["name"], "kind": it["kind"], "route": (it.get("implementation") or {}).get("route"),
                   "static": [], "verdict": "UNVERIFIED"}
        results[it["id"]] = r
        expr = julia_expr_for(it)
        if r["route"] == "builtin":
            table = BUILTIN_UNARY if it["kind"] == "unary_operator" else BUILTIN_BINARY | MATHWORLD_PREDICATES
            if it["name"] not in table:
                r["static"].append("not a known builtin")
            if it["name"] in MATHWORLD_PREDICATES:
                r["static"].append("mathworld-rl predicate: checked by the package, skipped here")
                r["verdict"] = "PACKAGE"
                continue
        elif r["route"] == "julia":
            if not JULIA_DEF_RE.match(expr or ""):
                r["static"].append("definition does not look like name(args) = expr")
            for stmt in (it.get("implementation") or {}).get("julia_preamble", []) or []:
                if stmt not in preamble:
                    preamble.append(stmt)
            if "SF." in (expr or "") and not preamble:
                preamble.append(SF_PREAMBLE)
        else:
            r["static"].append(f"route {r['route']}: nothing to run")
            r["verdict"] = "SKIPPED"
            continue
        pyf = python_callable(it)
        if isinstance(pyf, Exception):
            r["static"].append(f"python half does not evaluate: {pyf}")
        grid = GRID1 if it["kind"] == "unary_operator" else GRID2
        call = it["name"] if r["route"] == "julia" else expr
        spec_ops.append({"id": it["id"], "expr": expr, "call": call,
                         "grid": [[g] if not isinstance(g, tuple) else list(g) for g in grid]})

    live = None
    try:
        proc = subprocess.run([sys.executable, "-c", HARNESS], input=json.dumps({"preamble": preamble, "ops": spec_ops}),
                              capture_output=True, text=True, timeout=args.timeout)
        live = json.loads(proc.stdout.strip().splitlines()[-1]) if proc.stdout.strip() else None
        if live is None:
            print("julia harness produced no output:", proc.stderr[-500:], file=sys.stderr)
    except subprocess.TimeoutExpired:
        print(f"julia harness exceeded {args.timeout}s — UNVERIFIED (cold depot? run once with a longer --timeout)", file=sys.stderr)
    except Exception as exc:  # noqa: BLE001
        print(f"julia harness failed: {exc}", file=sys.stderr)

    if live and live.get("boot"):
        for it in ops:
            r = results[it["id"]]
            if r["verdict"] in ("PACKAGE", "SKIPPED"):
                continue
            lo = live["ops"].get(it["id"], {})
            if not lo.get("defined"):
                r["verdict"] = "FAILED"
                r["live"] = lo.get("error", "did not evaluate to a Julia function")
                continue
            grid = GRID1 if it["kind"] == "unary_operator" else GRID2
            pyf = python_callable(it)
            problems, rows = [], []
            for g, v64, v32 in zip(grid, lo["values64"], lo["values32"]):
                t64, x64 = parse_val(v64)
                t32, _ = parse_val(v32)
                args_ = (g,) if not isinstance(g, tuple) else g
                if t64.startswith("ERR"):
                    problems.append(f"throws at {args_}: {t64}")
                if t32.startswith("ERR"):
                    problems.append(f"throws for Float32 at {args_}: {t32}")
                elif t32 not in ("Float32",) and not t32.startswith("ERR"):
                    problems.append(f"Float32 input returns {t32} at {args_} (not type-generic)")
                py = None
                if callable(pyf):
                    try:
                        raw = pyf(*args_)
                        py = float(raw)
                    except Exception:  # noqa: BLE001
                        py = float("nan")
                    if it["kind"] == "predicate":
                        # python is the truth condition; compare only where Julia is defined
                        if x64 is not None and not math.isnan(x64) and bool(py) != (x64 == 1.0):
                            problems.append(f"truth condition disagrees at {args_}: julia {x64} vs python {bool(py)}")
                    elif x64 is not None and not same(x64, py):
                        problems.append(f"python half disagrees at {args_}: julia {x64} vs python {py}")
                rows.append({"args": list(args_), "julia": x64, "python": py})
            r["grid"] = rows
            r["problems"] = sorted(set(problems))
            r["verdict"] = "VERIFIED" if not problems else "FAILED"
        pre_bad = [p for p in live.get("preamble", []) if not p.get("ok")]
        if pre_bad:
            print("preamble failures:", pre_bad, file=sys.stderr)
        julia_v = live.get("julia")
    else:
        julia_v = None
        boot_err = (live or {}).get("error") if live else "pysr did not start"
        for r in results.values():
            if r["verdict"] == "UNVERIFIED":
                r["live"] = boot_err

    print(f"Julia: {julia_v or 'unavailable'}")
    for iid, r in results.items():
        line = f"{r['verdict']:<10} {iid:<12} ({r['kind']}, {r['route']})"
        if r.get("static"):
            line += "  static: " + "; ".join(r["static"])
        if r.get("problems"):
            line += "\n            " + "\n            ".join(r["problems"][:8])
        if r.get("live") and r["verdict"] != "VERIFIED":
            line += f"\n            {r['live']}"
        print(line)
    if args.json:
        Path(args.json).write_text(json.dumps({"julia": julia_v, "results": results}, indent=1), encoding="utf-8")
    if any(r["verdict"] == "FAILED" for r in results.values()):
        sys.exit(1)


if __name__ == "__main__":
    main()
