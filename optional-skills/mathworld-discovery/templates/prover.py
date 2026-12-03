"""Prover template: the provability measure rho (see references/provers.md).

The contract, in full:
  1. evaluate(statement: str) -> float in [0, 1]; higher = more provable.
  2. Never raise (machine-generated junk arrives constantly; score it low).
  3. Anything unpicklable is built inside prover_factory() (runs per worker).
  4. Latency is per-env-step wall clock; cache anything slow.
  5. Termination: strict_proof_check True -> exact 1.0; False -> threshold.

This template implements Pattern A (numerical held-out verifier).  For the
formal-prover shape (Lean etc.), replace the factory body with a
SubprocessProver over your translation + premise set -- nothing else changes.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
HELDOUT_CSV = HERE / "data" / "heldout.csv"

# Calibrate to the data's worst certified relative error; check it still
# separates competing hypotheses (references/provers.md).
REL_TOL = 1e-3
ABS_TOL = 1e-8


def load_heldout(path: Path = HELDOUT_CSV):
    with open(path, newline="") as fh:
        rows = [{k: float(v) for k, v in r.items() if _is_float(v)}
                for r in csv.DictReader(fh)]
    if not rows:
        raise ValueError(f"no held-out rows in {path}")
    return rows


def _is_float(v):
    try:
        float(v)
        return True
    except (TypeError, ValueError):
        return False


def score_statement(statement: str, rows) -> float:
    """Fraction of held-out rows satisfied.  Implement the parser/evaluator to
    match the conjecturer's grammar exactly: function-call predicates
    (equals/gt/lt/geq/leq/neq) and connectives (implies/conjunction/
    logical_neg), infix + - * / in terms, _0/_1 literals, columns as names.
    NaN propagates and counts as NOT satisfied (undefined is never 'false').

    Implement the grammar used by your experiment, with a defined score for
    malformed statements. Test it on true and false examples.
    """
    raise NotImplementedError("implement the domain-specific evaluator")


def prover_factory():
    from mathworld import CachedProver, FunctionProver

    rows = load_heldout()

    def rho(statement: str) -> float:
        try:
            return score_statement(str(statement), rows)
        except Exception:
            return 0.0  # contract #2

    return CachedProver(FunctionProver(rho, on_error=0.0),
                        cache_path=str(HERE / "data" / "prover_cache.pkl"),
                        flush_every=25)


if __name__ == "__main__":
    # Self-test (run after every dataset/tolerance change): a believed-true
    # statement ~1.0, a false mutation low, junk 0.0 without raising.
    # The believed-true statements are the recovery targets of vocabulary.yaml
    # (project root), written in the selected vocabulary by the math-vocabulary skill.
    p = prover_factory()
    statements = ["%%%", "", "equals(_1, _0)"]
    try:
        import yaml  # type: ignore

        manifest = yaml.safe_load(open(HERE.parent / "vocabulary.yaml"))
        statements = [t["statement"] for t in manifest.get("recovery_targets", [])] + statements
    except Exception as exc:  # noqa: BLE001
        print(f"(no recovery targets loaded: {exc})")
    for s in statements:
        print(f"rho({s!r}) = {p.evaluate(s)}")
