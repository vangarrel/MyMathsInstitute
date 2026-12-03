#!/usr/bin/env python3
"""Validate a vocabulary.yaml manifest (schema, names, implementation halves, budget,
expressibility of recovery targets).

    python validate_vocabulary.py vocabulary.yaml [--strict] [--quiet]

Exit status 1 on errors (warnings only in --strict). The active set is the
`status: selected` items; if nothing is selected yet, the `tier: core` items
are used so a fresh proposal can be checked before approval.
"""

from __future__ import annotations

import argparse
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vocab_common import (  # noqa: E402
    BUILTIN_BINARY, BUILTIN_UNARY, JULIA_DEF_RE, KINDS, MATHWORLD_LITERALS, MATHWORLD_PREDICATES,
    MATHWORLD_SCAFFOLDING, ROLES, ROUTES, STATUSES, TIERS, load_yaml, name_problems, selected_items,
    statement_tokens,
)

ARITH = {"+", "-", "*", "/", "^"}
NUMBER_RE = re.compile(r"^\d+(?:\.\d+)?(?:[eE][+-]?\d+)?$")


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def check_item(it: dict, rep: Report, ids: set[str]) -> None:
    _searchable = it.get("kind") in {"column", "constant", "unary_operator",
                                     "binary_operator", "predicate"} \
        and it.get("role", "feature") != "metadata"
    if _searchable and not str(it.get("latex", "") or "").strip():
        rep.warn(f"item {it.get('id')}: no `latex` definition — required for the "
                 "TeX decision document (vocab_to_tex.py will refuse to render)")

    iid = it.get("id", "<no id>")
    tag = f"item {iid}"
    for key in ("id", "kind", "name", "tier", "implementation"):
        if key not in it:
            rep.err(f"{tag}: missing '{key}'")
    kind, tier, status = it.get("kind"), it.get("tier"), it.get("status", "proposed")
    if kind not in KINDS:
        rep.err(f"{tag}: kind '{kind}' not in {sorted(KINDS)}")
    if tier not in TIERS:
        rep.err(f"{tag}: tier '{tier}' not in {sorted(TIERS)}")
    if status not in STATUSES:
        rep.err(f"{tag}: status '{status}' not in {sorted(STATUSES)}")
    if not it.get("sources"):
        rep.warn(f"{tag}: no sources — the user decides on evidence; cite a paper, OEIS id, 'statement' or 'data'")
    elif tier == "core" and set(it["sources"]) <= {"recall"}:
        rep.warn(f"{tag}: core tier but only source is recall")
    if not it.get("why"):
        rep.warn(f"{tag}: no 'why'")

    name = str(it.get("name", ""))
    is_builtin_op = kind in ("unary_operator", "binary_operator", "predicate") and \
        (it.get("implementation") or {}).get("route") == "builtin"
    if not is_builtin_op:
        # builtin operators legitimately carry PySR/mathworld names ('+', 'log', 'equals');
        # naming rules apply to columns, constants and custom operators.
        for p in name_problems(name, reserved=MATHWORLD_PREDICATES | MATHWORLD_SCAFFOLDING | MATHWORLD_LITERALS):
            rep.err(f"{tag}: name '{name}': {p}")
    if kind == "constant" and not name.startswith("_"):
        rep.err(f"{tag}: constant names start with '_' (convention shared with mathworld-rl's _0/_1)")
    if kind == "column" and name.startswith("_"):
        rep.err(f"{tag}: column names must not start with '_' (reserved for constants)")
    if kind == "column" and it.get("role") not in ROLES:
        rep.err(f"{tag}: columns need role in {sorted(ROLES)}")

    impl = it.get("implementation") or {}
    route = impl.get("route")
    if route not in ROUTES:
        rep.err(f"{tag}: implementation.route '{route}' not in {sorted(ROUTES)}")
        return
    if kind in ("column", "constant") and route not in ("precompute", "blocked"):
        rep.err(f"{tag}: a {kind} must be precompute (or blocked), not '{route}'")
    if route == "precompute":
        for key in ("recipe", "cost", "precision"):
            if key not in impl:
                rep.err(f"{tag}: precompute needs implementation.{key}")
        for dep in impl.get("independent_of", []) or []:
            if dep not in ids:
                rep.warn(f"{tag}: independent_of '{dep}' is not an item id")
    if route == "blocked":
        if not impl.get("unblock"):
            rep.err(f"{tag}: blocked items must say what would unblock them (implementation.unblock)")
        if status == "selected":
            rep.err(f"{tag}: blocked items cannot be selected")
    if kind in ("unary_operator", "binary_operator", "predicate"):
        if route == "builtin":
            table = BUILTIN_UNARY if kind == "unary_operator" else BUILTIN_BINARY | MATHWORLD_PREDICATES
            if name not in table:
                rep.err(f"{tag}: '{name}' is not a known builtin {kind}; use route julia with a definition")
            if kind == "predicate" and name not in MATHWORLD_PREDICATES and name not in {
                "greater", "less", "greater_equal", "less_equal", "logical_or", "logical_and"}:
                rep.err(f"{tag}: builtin predicate '{name}' unknown")
        elif route == "julia":
            jdef = impl.get("julia", "")
            m = JULIA_DEF_RE.match(jdef or "")
            if not m:
                rep.err(f"{tag}: implementation.julia must be a definition 'name(args) = expr'")
            else:
                fname, argstr = m.group(1), m.group(2)
                nargs = len([a for a in argstr.split(",") if a.strip()])
                if fname != name:
                    rep.err(f"{tag}: julia definition defines '{fname}' but item name is '{name}'")
                want = 1 if kind == "unary_operator" else 2
                if nargs != want:
                    rep.err(f"{tag}: {kind} must take {want} argument(s); definition takes {nargs}")
                if "SF." in jdef and not any("SpecialFunctions" in s for s in impl.get("julia_preamble", []) or []):
                    rep.err(f"{tag}: definition uses SF. but julia_preamble does not bind SF (see catalogue §4)")
                if ";" in jdef or "\n" in jdef.strip():
                    rep.err(f"{tag}: one definition per string — no ';' chains or newlines")
                if "try" in jdef:
                    rep.warn(f"{tag}: try/catch inside an operator is slow; guard the domain explicitly")
                if re.search(r"NaN64|NaN32|Float64\(|Float32\(", jdef):
                    rep.warn(f"{tag}: prefer oftype(x, NaN)/float(x) so the operator stays type-generic")
            if not impl.get("python"):
                rep.err(f"{tag}: julia route needs implementation.python (math-only lambda; truth condition for predicates)")
            else:
                try:
                    fn = eval(impl["python"], {"__builtins__": {}, "math": math, "abs": abs})  # noqa: S307
                    if not callable(fn):
                        rep.err(f"{tag}: implementation.python must evaluate to a callable")
                except Exception as exc:  # noqa: BLE001
                    rep.err(f"{tag}: implementation.python does not evaluate in mathworld-rl's namespace "
                            f"(only `math` and `abs` are in scope): {type(exc).__name__}: {exc}")
            if impl.get("sympy"):
                try:
                    compile(impl["sympy"], f"<{iid}.sympy>", "eval")
                except SyntaxError as exc:
                    rep.warn(f"{tag}: implementation.sympy is not a Python expression ({exc.msg})")
    if it.get("pre_assembled_target") and status == "selected":
        rep.err(f"{tag}: is flagged pre_assembled_target — it must stay out of the vocabulary")


def check_budget(data: dict, active: list[dict], rep: Report) -> None:
    b = data.get("budget", {}) or {}
    feats = [i for i in active if i.get("kind") == "column" and i.get("role") == "feature"]
    consts = [i for i in active if i.get("kind") == "constant"]
    un = [i for i in active if i.get("kind") == "unary_operator"]
    bi = [i for i in active if i.get("kind") == "binary_operator" and i.get("name") not in ARITH | {"equals"}]
    n_feat = len(feats) + len(consts)
    if n_feat > b.get("max_feature_columns", 12):
        rep.warn(f"budget: {n_feat} searched columns (features + constants) > max_feature_columns {b.get('max_feature_columns', 12)}")
    if len(un) > b.get("max_extra_unary", 4):
        rep.warn(f"budget: {len(un)} unary operators > max_extra_unary {b.get('max_extra_unary', 4)}")
    if len(bi) > b.get("max_extra_binary", 2):
        rep.warn(f"budget: {len(bi)} non-arithmetic binary operators > max_extra_binary {b.get('max_extra_binary', 2)}")
    if not feats:
        rep.err("budget: no feature columns in the active set")
    pops = [i for i in feats if i.get("varies_across")]
    if not pops:
        rep.warn("no feature column declares varies_across — the Skeptic needs population descriptors to reweight")
    if any((i.get("implementation") or {}).get("precision", "exact") != "exact" for i in feats):
        if not any(i.get("kind") == "column" and i.get("role") == "metadata" for i in data.get("items", [])):
            rep.warn("float-precision features but no metadata column with an error estimate (prover tolerance calibration)")


def check_targets(data: dict, active: list[dict], rep: Report) -> None:
    names = {i["name"] for i in active if "name" in i}
    ops = names | ARITH | MATHWORLD_PREDICATES | MATHWORLD_SCAFFOLDING | MATHWORLD_LITERALS | {"(", ")", ","}
    for t in data.get("recovery_targets", []) or []:
        st = t.get("statement", "")
        unknown = sorted({tok for tok in statement_tokens(st) if tok not in ops and not NUMBER_RE.match(tok)})
        if unknown:
            rep.err(f"recovery target {t.get('id')}: not expressible with the active set — unknown tokens {unknown}")
        literals = sorted({tok for tok in statement_tokens(st) if NUMBER_RE.match(tok) and tok not in ("0", "1")})
        if literals:
            rep.warn(f"recovery target {t.get('id')}: numeric literal(s) {literals} — mathworld-rl does not fit "
                     f"constants (should_optimize_constants=False); provide them as constant columns (_2, _pi) "
                     f"or rewrite the target without them")
        if not st:
            rep.warn(f"recovery target {t.get('id')}: empty statement")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest")
    ap.add_argument("--strict", action="store_true", help="warnings are errors")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    data = load_yaml(args.manifest)
    rep = Report()
    items = data.get("items", [])
    ids = [i.get("id") for i in items]
    if len(set(ids)) != len(ids):
        rep.err(f"duplicate ids: {sorted({i for i in ids if ids.count(i) > 1})}")
    lower = {}
    for it in items:
        n = str(it.get("name", "")).lower().replace("_", "")
        if n in lower and lower[n] != it.get("id"):
            rep.err(f"names '{it.get('name')}' and item {lower[n]} differ only by case/underscore")
        lower[n] = it.get("id")
    for it in items:
        check_item(it, rep, set(ids))
    active = selected_items(data)
    basis = "selected"
    if not active:
        active = selected_items(data, include_core_proposed=True)
        basis = "core (nothing selected yet)"
    check_budget(data, active, rep)
    check_targets(data, active, rep)
    if not args.quiet:
        print(f"{args.manifest}: {len(items)} items; active set = {basis}: {len(active)} items")
        for e in rep.errors:
            print("ERROR  ", e)
        for w in rep.warnings:
            print("warning", w)
        print(f"{len(rep.errors)} errors, {len(rep.warnings)} warnings")
    if rep.errors or (args.strict and rep.warnings):
        sys.exit(1)


if __name__ == "__main__":
    main()
