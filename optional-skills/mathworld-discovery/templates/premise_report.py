#!/usr/bin/env python
"""Post-run triage: what did this run actually prove, and what should retire?

The environment refuses *reward* to statements whose atoms are uniform (true on
every datapoint, or on none) but it does not hide them: `_append_training_hits`
writes every env-step with provability exactly 1.0 to
`<save_dir>/<run-id>_train_hits.csv`, gated or not, terminating or not. So the
pool of uniform-but-proved statements — the candidate premises — is sitting in
that file mixed in with the contingent hits, and nothing downstream separates
them. This script does.

The separation matters because **uniform does not mean worthless**. A statement
true on all of D may be an identity of the operator set (`binom(v, 1) = v`) or a
real theorem about the whole class of objects that someone would have had to
prove. The environment cannot tell, and treats both the same way — correctly, in
that neither teaches the agents which object is which. The difference matters to
*you*, so every uniform statement is listed here in full, never summarised as a
count, with the verdict left explicitly unjudged for a human (or a later judging
pass) to make.

    python premise_report.py --experiment marl_<domain>.experiment:SPEC \
        --hits model_checkpoints/<run-id>_train_hits.csv \
        --eval eval.csv --vocabulary vocabulary.yaml \
        --out premise_candidates.md

Writes a ranked markdown report and a `premises:` YAML block to paste into
`vocabulary.yaml` (via the math-vocabulary update path, so the user approves each
addition). Imports mathworld, so run it in the venv that trained — evaluation
goes through the package's own `evaluate_conjecture_on_dataset`, the same path
the environment's uniformity check uses, rather than a reimplementation that
could disagree with it.
"""

from __future__ import annotations

import argparse
import copy
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

# mathworld (hence Julia) must be imported before torch; importing it first here
# keeps this script safe to run inside a session that later imports torch.
from mathworld import (
    ArrayDataset,
    evaluate_conjecture_on_dataset,
    get_default_conjecture_builder,
    load_experiment,
)

CONSTANT_NAMES = re.compile(r"^_\d+$")


# --------------------------------------------------------------------------- io
def read_statements(paths, kind):
    """(statement, score, terminated, source) from a hits or eval CSV."""
    out = []
    for path in paths:
        p = Path(path)
        if not p.exists():
            print(f"  (no {p})", file=sys.stderr)
            continue
        with open(p, newline="") as fh:
            for rec in csv.DictReader(fh):
                stmt = (rec.get("conjecture") or "").strip()
                if not stmt:
                    continue
                try:
                    score = float(rec.get("provability_score", "nan"))
                except ValueError:
                    score = float("nan")
                term = str(rec.get("terminated", "")).lower() == "true"
                out.append((stmt, score, term, f"{kind}:{p.name}"))
    return out


def load_premises(vocab_path):
    """Existing premise statements, normalised. Kept dependency-free: the YAML is
    scanned for `statement:` lines under `premises:` rather than parsed."""
    p = Path(vocab_path) if vocab_path else None
    if not p or not p.exists():
        return set()
    known, in_premises = set(), False
    for line in p.read_text().splitlines():
        if re.match(r"^\S", line):
            in_premises = line.startswith("premises:")
            continue
        if in_premises:
            m = re.search(r"statement:\s*[\"']?(.+?)[\"']?\s*$", line)
            if m:
                known.add(normalise(m.group(1)))
    return known


def normalise(stmt):
    return re.sub(r"\s+", "", stmt)


# ------------------------------------------------------------------- evaluation
def truth_fraction(dataset, builder, stmt):
    """Fraction of rows on which the statement holds, by the package's own path."""
    n = dataset.feature_matrix.shape[0]
    vals = evaluate_conjecture_on_dataset(
        dataset=dataset,
        conjecture=stmt,
        data_vector_to_use=np.ones(n, dtype=np.float64),
        builder=builder,
    )
    return float(np.sum(vals)) / n


def split_atoms(stmt, scaffolding_ops):
    """Top-level atomic blocks of a scaffolded statement.

    Splits on the scaffolding connectives only (implies/conjunction/logical_neg/...
    as configured), leaving the atoms the uniformity gate actually scores. Returns
    [stmt] when the statement is a bare atom.
    """
    pattern = re.compile(r"^(" + "|".join(re.escape(o) for o in scaffolding_ops) + r")\(")
    stmt = stmt.strip()
    m = pattern.match(stmt) if scaffolding_ops else None
    if not m or not stmt.endswith(")"):
        return [stmt]
    inner, depth, parts, buf = stmt[m.end():-1], 0, [], ""
    for ch in inner:
        if ch == "," and depth == 0:
            parts.append(buf)
            buf = ""
            continue
        depth += (ch == "(") - (ch == ")")
        buf += ch
    parts.append(buf)
    atoms = []
    for part in parts:
        atoms.extend(split_atoms(part, scaffolding_ops))
    return [a for a in atoms if a]


def scrambled(dataset, rng):
    """Same columns, independently permuted: destroys every relation between
    quantities while preserving each column's marginal. A statement still true
    everywhere afterwards is an identity of the operators, not a fact about the
    objects."""
    matrix = np.array(dataset.feature_matrix, copy=True)
    for j in range(matrix.shape[1]):
        rng.shuffle(matrix[:, j])
    try:
        clone = copy.copy(dataset)
        clone._feature_matrix = matrix  # ArrayDataset's backing store
        _ = clone.feature_matrix
        return clone
    except Exception:
        return ArrayDataset(matrix, list(dataset.variable_names), append_constants=False)


IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def unknown_names(stmt, dataset, operators):
    """Identifiers that are neither an operator nor a column of the CURRENT dataset.

    A statement from an older run can mention a column the vocabulary has since
    dropped; it evaluates to false everywhere and would otherwise be filed as a
    degenerate atom rather than as unevaluable.
    """
    allowed = set(operators) | set(dataset.variable_names)
    return sorted({n for n in IDENT.findall(stmt) if n not in allowed})


def mentions_real_columns(stmt, dataset):
    """Data columns (not appended constants, not constant-valued) the statement uses."""
    used = []
    for j, name in enumerate(dataset.variable_names):
        if CONSTANT_NAMES.match(name):
            continue
        if not re.search(rf"\b{re.escape(name)}\b", stmt):
            continue
        if len(set(dataset.feature_matrix[:, j].tolist())) > 1:
            used.append(name)
    return used


# ---------------------------------------------------------------------- classify
def classify(stmt, dataset, builder, scaffolding_ops, known, rng, trials,
             operators=()):
    """Classify by the criterion the environment actually applies: uniformity of
    the ATOMS, not of the whole statement.

    A composite whose atoms all split the data is the target shape — the paper's
    `implies(b_1 = 0, V - E + F = 2)` is true on every row *and* is the discovery.
    Judging by whole-statement truth would file exactly the results you want under
    "trivial", which is the mistake this whole file exists to prevent.
    """
    stale = unknown_names(stmt, dataset, operators)
    if stale:
        return dict(statement=stmt, frac=float("nan"), atoms=[], columns=[],
                    uniform_atoms=[], scramble_survives=None, unknown=stale,
                    verdict="STALE")

    frac = truth_fraction(dataset, builder, stmt)
    atoms = split_atoms(stmt, scaffolding_ops)
    atom_fracs = [(a, truth_fraction(dataset, builder, a)) for a in atoms]
    uniform_atoms = [a for a, f in atom_fracs if f in (0.0, 1.0)]
    cols = mentions_real_columns(stmt, dataset)

    survives = None
    if len(atoms) == 1 and frac == 1.0:
        survives = all(
            truth_fraction(scrambled(dataset, rng), builder, stmt) == 1.0
            for _ in range(trials)
        )

    if normalise(stmt) in known:
        verdict = "KNOWN"
    elif not uniform_atoms:
        verdict = "CONTINGENT"        # every atom discriminates: reachable, real
    elif len(atoms) > 1:
        verdict = "UNIFORM-ATOM"      # composite with a dead atom: unreachable
    elif frac != 1.0:
        verdict = "EMPTY-ATOM"        # true on NO row
    elif not cols or survives:
        verdict = "VACUOUS"
    else:
        verdict = "UNIFORM"
    return dict(statement=stmt, frac=frac, atoms=atom_fracs, columns=cols,
                uniform_atoms=uniform_atoms, scramble_survives=survives,
                unknown=[], verdict=verdict)


ORDER = ["CONTINGENT", "UNIFORM", "UNIFORM-ATOM", "VACUOUS", "EMPTY-ATOM",
         "STALE", "KNOWN"]
BLURB = {
    "CONTINGENT": "every atom discriminates between objects, so the gate lets this "
                  "through — a discovery in the ordinary sense, and the shape the "
                  "targets have. Check against the recovery targets, and note that "
                  "being true on *all* rows is what makes it a theorem, not a "
                  "triviality: the atoms are what must split.",
    "UNIFORM": "a single atom, true on every row, mentioning varying data columns "
               "and NOT surviving a column scramble — so it says something about "
               "these objects. **Candidate premise, and possibly a real "
               "discovery.** Promote every one of them (they cannot be found "
               "again anyway), but read each first and record the judgement.",
    "UNIFORM-ATOM": "the composite may split the data but at least one of its atoms "
                    "does not, so the gate refuses it reward. Each uniform atom is "
                    "listed below as a promotion candidate in its own right — that "
                    "is often where an interesting identity is hiding.",
    "VACUOUS": "true on every row, and either mentions no varying data column or "
               "survives a column scramble: an identity of the operator set, true "
               "of any dataset. Promote so it stops being rediscovered; no "
               "judgement needed.",
    "EMPTY-ATOM": "true on no row at all — also uniform, also gated. Usually a sign "
                  "the atom is malformed or the tolerance is wrong.",
    "STALE": "mentions a name that is neither an operator nor a column of the "
             "current dataset — from a run under an older vocabulary. Not "
             "evaluable here; re-check it against the dataset it came from before "
             "concluding anything.",
    "KNOWN": "already in the premise set. Rediscovery means the premise is not "
             "reaching the prover, or the gate is bypassed (single-block run).",
}
KIND = {"UNIFORM": "uniform-on-this-data", "VACUOUS": "operator-identity",
        "EMPTY-ATOM": "false-on-this-data"}


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--experiment", required=True, help="module:SPEC")
    ap.add_argument("--hits", nargs="*", default=[], help="<run-id>_train_hits.csv")
    ap.add_argument("--eval", nargs="*", default=[], help="evaluation CSV(s)")
    ap.add_argument("--vocabulary", default="vocabulary.yaml")
    ap.add_argument("--out", default="premise_candidates.md")
    ap.add_argument("--scramble-trials", type=int, default=5)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    if not args.hits and not args.eval:
        ap.error("give at least one --hits or --eval file")

    spec = load_experiment(args.experiment)
    dataset = spec.dataset_factory(0)
    env_config = dict(spec.env_config or {})
    builder = get_default_conjecture_builder(user_config={"multi_agent_env": env_config})
    scaffolding_ops = list(env_config.get("scaffolding_binary_operators", [])) + \
        list(env_config.get("scaffolding_unary_operators", []))
    # An operator entry is a bare name or a {"name": ..., "julia": ...} declaration.
    operators = set(scaffolding_ops)
    for key in ("atomic_binary_operators", "atomic_unary_operators",
                "atomic_predicate_operators"):
        for op in env_config.get(key, []) or []:
            operators.add(op["name"] if isinstance(op, dict) else str(op))
    known = load_premises(args.vocabulary)
    rng = np.random.default_rng(args.seed)

    records = read_statements(args.hits, "train") + read_statements(args.eval, "eval")
    if not records:
        print("no statements found — a hit-free run writes no train_hits.csv")
        return 0

    seen = {}
    for stmt, score, term, src in records:
        key = normalise(stmt)
        e = seen.setdefault(key, dict(statement=stmt, n=0, best=0.0,
                                      terminated=False, sources=set()))
        e["n"] += 1
        e["best"] = max(e["best"], 0.0 if score != score else score)
        e["terminated"] |= term
        e["sources"].add(src)

    rows = []
    for e in seen.values():
        r = classify(e["statement"], dataset, builder, scaffolding_ops, known,
                     rng, args.scramble_trials, operators)
        r.update(count=e["n"], best=e["best"], terminated=e["terminated"],
                 sources=sorted(e["sources"]))
        rows.append(r)

    by_verdict = defaultdict(list)
    for r in rows:
        by_verdict[r["verdict"]].append(r)

    # An interesting identity often appears only as an atom inside a composite the
    # gate then refuses. Pull every distinct uniform atom out and classify it in
    # its own right, so it cannot be lost with the statement that carried it.
    atom_rows, seen_atoms = [], {normalise(r["statement"]) for r in rows}
    for r in rows:
        for atom in r["uniform_atoms"]:
            key = normalise(atom)
            if key in seen_atoms:
                continue
            seen_atoms.add(key)
            a = classify(atom, dataset, builder, scaffolding_ops, known, rng,
                         args.scramble_trials, operators)
            a.update(count=0, best=1.0, terminated=False,
                     sources=[f"atom-of:{r['statement']}"])
            atom_rows.append(a)
    for a in atom_rows:
        by_verdict[a["verdict"]].append(a)
    rows.extend(atom_rows)

    lines = ["# Premise candidates and run triage", "",
             f"experiment: `{args.experiment}`  |  distinct statements: {len(rows)}"
             f" (incl. {len(atom_rows)} atoms lifted out of composites)"
             f"  |  rows: {dataset.feature_matrix.shape[0]}", "",
             "Classification follows the environment's own criterion: a statement is",
             "gated when one of its **atoms** is uniform, never because the statement",
             "as a whole is true everywhere — that is what a theorem looks like.", "",
             "| verdict | count |", "| --- | --- |"]
    lines += [f"| {v} | {len(by_verdict[v])} |" for v in ORDER if by_verdict[v]]
    lines.append("")

    for v in ORDER:
        group = sorted(by_verdict[v], key=lambda r: -r["count"])
        if not group:
            continue
        lines += [f"## {v} ({len(group)})", "", BLURB[v], ""]
        for r in group:
            lines.append(f"- `{r['statement']}`")
            if r["verdict"] == "STALE":
                lines.append("  - not in the current vocabulary: "
                             + ", ".join(f"`{n}`" for n in r["unknown"]))
                continue
            lines.append(f"  - true on {r['frac']:.4f} of rows; seen {r['count']}x"
                         + ("; terminated an episode" if r["terminated"] else "")
                         + ("; lifted out of a composite" if not r["count"] else ""))
            if len(r["atoms"]) > 1:
                lines.append("  - atoms: " + ", ".join(
                    f"`{a}` = {f:.4f}" for a, f in r["atoms"]))
            lines.append("  - varying columns used: "
                         + (", ".join(f"`{c}`" for c in r["columns"]) or "**none**"))
            if r["scramble_survives"] is not None:
                lines.append("  - survives column scramble: "
                             + ("yes → operator identity" if r["scramble_survives"]
                                else "no → depends on the objects"))
            if v in ("UNIFORM", "EMPTY-ATOM"):
                lines.append("  - judged: **no** — decide whether this was a genuine "
                             "discovery before it becomes background")
        lines.append("")

    promote = by_verdict["UNIFORM"] + by_verdict["VACUOUS"] + by_verdict["EMPTY-ATOM"]
    if promote:
        lines += ["## Paste under `premises:` in vocabulary.yaml", "",
                  "Everything true on every row retires, whichever kind it was; the",
                  "`judged` field is what a later pass rules on. Go through the",
                  "math-vocabulary update path so the user approves each addition.",
                  "", "```yaml", "premises:"]
        for i, r in enumerate(promote):
            src = ", ".join(f'"{s}"' for s in r["sources"])
            lines += [
                f"  - id: run_promoted_{i}",
                f'    statement: "{r["statement"]}"',
                f"    sources: [{src}]",
                f'    scope: "true on all {dataset.feature_matrix.shape[0]} rows '
                f'of the current dataset"',
                f"    kind: {KIND[r['verdict']]}",
            ]
            if r["verdict"] == "VACUOUS":
                # The scramble test IS the judgement for this class: an identity
                # that holds after the columns are permuted is not about the objects.
                lines += ['    judged: true',
                          '    verdict: "operator identity, not a discovery"']
            else:
                lines += ["    judged: false            # was this a genuine discovery?",
                          '    verdict: ""              # filled by the judging pass']
        lines += ["```", ""]

    Path(args.out).write_text("\n".join(lines) + "\n")
    Path(args.out).with_suffix(".json").write_text(
        json.dumps([{k: v for k, v in r.items() if k != "atoms"} for r in rows],
                   indent=2, default=str) + "\n")

    print(f"wrote {args.out} (+ .json)")
    for v in ORDER:
        if by_verdict[v]:
            print(f"  {v:13s} {len(by_verdict[v]):3d}")
    if by_verdict["UNIFORM"]:
        print("\nUNIFORM statements are candidate premises AND candidate discoveries "
              "— read them before promoting:")
        for r in by_verdict["UNIFORM"]:
            print(f"  {r['statement']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
