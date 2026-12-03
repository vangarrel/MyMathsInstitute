"""Shared helpers for the math-vocabulary scripts (stdlib + PyYAML; sympy optional).

Everything version-sensitive about PySR lives here in one place:
  * the builtin operator names PySR/SymbolicRegression.jl accept by bare name,
  * the sympy-mapping names PySR reserves (variable names must avoid them),
  * the mathworld-rl predicates that ship with the package.
Checked against PySR 1.5.x / SymbolicRegression.jl 1.11 (2026-08).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

# --- PySR / SymbolicRegression.jl facts ------------------------------------------------

# Binary operators usable by bare name (PySR maps '/'->div and '^'/'pow'->safe_pow).
BUILTIN_BINARY = {
    "+", "-", "*", "/", "^", "pow", "max", "min", "mod", "cond", "greater", "less",
    "greater_equal", "less_equal", "logical_or", "logical_and", "hypot", "atan", "rem",
    "plus", "sub", "mult", "div",
}
# Unary operators usable by bare name (safe versions substituted by Options()).
BUILTIN_UNARY = {
    "neg", "abs", "square", "cube", "inv", "sqrt", "cbrt", "exp", "exp2", "exp10", "expm1",
    "log", "log2", "log10", "log1p", "sin", "cos", "tan", "sinh", "cosh", "tanh", "asin",
    "acos", "atan", "asinh", "acosh", "atanh", "atanh_clip", "erf", "erfc", "gamma", "relu",
    "round", "floor", "ceil", "sign", "trunc",
}
# Builtins whose sympy export PySR does NOT know (declare as custom to get a sympy half).
BUILTIN_WITHOUT_SYMPY = {"hypot", "rem", "exp2", "exp10", "expm1", "trunc", "atan2"}
# mathworld-rl's shipped NaN-propagating predicates and scaffolding connectives.
MATHWORLD_PREDICATES = {"equals", "gt", "lt", "geq", "leq", "neq"}
MATHWORLD_SCAFFOLDING = {"implies", "conjunction", "logical_neg"}
# Literal columns mathworld-rl appends itself when append_constants=True.
MATHWORLD_LITERALS = {"_0", "_1"}

SF_PREAMBLE = (
    'const SF = Base.loaded_modules[Base.PkgId(Base.UUID('
    '"276daf66-3868-5448-9aa4-cd146d93841b"), "SpecialFunctions")]'
)

NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
JULIA_DEF_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)\s*=")

KINDS = {"column", "unary_operator", "binary_operator", "predicate", "constant"}
ROUTES = {"precompute", "builtin", "julia", "blocked"}
TIERS = {"core", "optional", "speculative"}
STATUSES = {"proposed", "selected", "rejected", "deferred"}
ROLES = {"feature", "metadata"}


def load_yaml(path: str | Path) -> dict:
    try:
        import yaml  # type: ignore
    except ImportError:  # pragma: no cover
        sys.exit("PyYAML is required: pip install pyyaml")
    with open(path, encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    if not isinstance(data, dict) or "items" not in data:
        sys.exit(f"{path}: not a vocabulary manifest (no top-level 'items')")
    return data


def dump_yaml(data: dict, path: str | Path) -> None:
    import yaml  # type: ignore

    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(data, fh, sort_keys=False, allow_unicode=True, width=100)


PYSR_SYMPY_NAMES = {
    "div", "inv", "mult", "sqrt", "sqrt_abs", "cbrt", "square", "cube", "plus", "sub",
    "neg", "pow", "pow_abs", "cos", "sin", "tan", "cosh", "sinh", "tanh", "exp", "acos",
    "asin", "atan", "acosh", "acosh_abs", "asinh", "atanh", "atanh_clip", "abs", "mod",
    "erf", "erfc", "log", "log10", "log2", "log1p", "log_abs", "log10_abs", "log2_abs",
    "log1p_abs", "floor", "ceil", "sign", "gamma", "round", "max", "min", "greater",
    "less", "greater_equal", "less_equal", "cond", "logical_or", "logical_and", "relu",
}


def pysr_sympy_names() -> set[str]:
    """Names PySR's sympy exporter reserves; variables may not use them.

    Static copy of `pysr.export_sympy.sympy_mappings` (PySR 1.5.x): importing pysr here
    would boot Julia. Refresh the set when PySR changes.
    """
    return set(PYSR_SYMPY_NAMES)


def sympy_namespace() -> set[str]:
    try:
        import sympy  # type: ignore

        return set(sympy.__dict__.keys())
    except Exception:
        return set()


def name_problems(name: str, *, reserved: set[str] | None = None) -> list[str]:
    """Why `name` is not an acceptable variable/operator name (empty = fine)."""
    probs = []
    if not NAME_RE.match(name):
        probs.append("not an identifier ([A-Za-z_][A-Za-z0-9_]*)")
    if name in pysr_sympy_names():
        probs.append("collides with a PySR operator/sympy-export name")
    if name in sympy_namespace():
        probs.append("collides with a sympy top-level name (PySR refuses it as a variable)")
    if reserved and name in reserved:
        probs.append("reserved by mathworld-rl")
    if len(name) > 10:
        probs.append("longer than 10 chars (appears in every printed conjecture)")
    return probs


TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*|\d+(?:\.\d+)?(?:[eE][+-]?\d+)?|[-+*/^(),]")


def statement_tokens(statement: str) -> list[str]:
    return TOKEN_RE.findall(statement)


def selected_items(data: dict, *, include_core_proposed: bool = False) -> list[dict]:
    out = []
    for it in data.get("items", []):
        st = it.get("status", "proposed")
        if st == "selected" or (include_core_proposed and st == "proposed" and it.get("tier") == "core"):
            out.append(it)
    return out


def items_by_kind(items: list[dict]) -> dict[str, list[dict]]:
    d: dict[str, list[dict]] = {k: [] for k in KINDS}
    for it in items:
        d.setdefault(it.get("kind", "?"), []).append(it)
    return d
