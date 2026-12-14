# Lean Verification Protocol

## Purpose

For a research note or article, state all necessary input conjectures in Section 0 or specify that none are needed. Give established results their own precise source references. Auto-formalise every subsequent deduction in Lean, including final assembly. Map each TeX label to the exact type, inputs, build and axiom report. Pass conjectures explicitly. Use checked library declarations and prove their specialisations. Report named literature parameters without a formal proof as remaining formal dependencies. Distinguish written proof, checked implication, missing formal work and missing mathematics. Recheck affected applications after changes.

## When to use Lean

For a bounded task or to order work on the full article, prioritise claims that are

- precise and local;
- central enough that a hidden error would matter;
- already close to definitions available in Lean or mathlib;
- algebraic, finite, order-theoretic, combinatorial, or elementary analytic;
- separable from large amounts of domain infrastructure.

If a prerequisite is missing, work on the necessary definitions or isolate the missing dependency and continue independent deductions. Preserve the full formal target unless the user narrows it.

## Isolation

Give each Lean critic a unique directory:

```text
critic/lean/task-01/
critic/lean/task-02/
```

Agents must not edit the same Lean file or shared project configuration concurrently. If both tasks need the same environment, create a common read-only project scaffold first, then give each task a separate source module.

## Environment selection

1. Prefer an existing repository Lean project containing `lakefile.lean` or `lakefile.toml` and `lean-toolchain`.
2. Otherwise, use an existing reusable mathlib project if the user has provided one.
3. Create a new project only when local tools and permissions allow it and the setup cost is justified.
4. Record the Lean version, mathlib revision, and build command.
5. Never report `verified` when code was not actually compiled.

## Required files per task

```text
Main.lean or a named module
claim_map.json
compile.log
report.tex
```

Recommended `claim_map.json`:

```json
{
  "schema_version": 1,
  "natural_claim_id": "C12",
  "natural_statement": "Exact statement from answer.tex",
  "answer_location": "answer.tex, Lemma 4.2",
  "lean_declaration": "claim_C12",
  "lean_file": "Main.lean",
  "assumption_mapping": [
    {
      "natural": "R is a commutative ring",
      "lean": "[CommRing R]",
      "match": "exact"
    }
  ],
  "coverage": "exact|weaker|stronger|partial|mismatch",
  "compile_status": "passed|failed|not_run",
  "uses_axioms_or_sorry": false,
  "canonical_proof_sha256": "SHA-256 of answer.tex",
  "lean_source_sha256": "SHA-256 of Main.lean",
  "alignment_review": "alignment_review.json",
  "notes": []
}
```

## Compilation

Inside a Lake project, use commands such as:

```bash
lake env lean path/to/Main.lean
lake build
```

For a standalone file with a usable Lean environment:

```bash
lean Main.lean
```

Capture stdout, stderr, command, exit status, and tool version in `compile.log`.

## Prohibited shortcuts

A verified task must contain none of:

- `sorry`;
- `admit` or equivalent unsound placeholders;
- an added axiom that encodes the claim;
- a hypothesis that is simply the desired conclusion;
- a materially stronger assumption absent from the natural theorem;
- a finite-instance proof presented as a general theorem;
- a theorem name collision that causes an imported theorem to be mistaken for the new result.

The critic must inspect declarations and assumptions, not merely rely on a zero exit code.

## Coverage statuses

- `exact`: Lean theorem and assumptions match the natural-language claim.
- `stronger`: Lean proves a genuinely stronger statement under no stronger assumptions; explain why.
- `weaker`: Lean proves only a weaker statement; it cannot verify the natural claim.
- `partial`: Lean verifies a sublemma or special case.
- `mismatch`: formal and natural statements are not meaningfully aligned.

Only `exact`, or a justified `stronger`, may count as verification of the claim.

## Declaration, axiom, and alignment audit

Compilation and the coverage label are insufficient. For every named declaration, retain its elaborated type and transitive `#print axioms` output. Check implicit parameters, typeclasses, domains, coercions and definitions against the actual natural statement. A reviewer other than the formalizer must audit this mapping and bind the verdict to the canonical proof, source file, and claim-map hashes. For `stronger` coverage supply the checked implication to the manuscript claim.

Permit only `propext`, `Classical.choice`, and `Quot.sound` by default (fewer if the mathematical contract requires). Reject `sorryAx` and custom result-assuming axioms, including through imports. Native evaluation may use `Lean.trustCompiler` or per-invocation native axioms depending on the Lean version; disclose additional trust and never call it ordinary kernel-only evidence. The legacy `uses_axioms_or_sorry` field denotes disallowed trust/placeholders, not the conventional foundational axioms.

For this gate, keep one `claim_map.json` per formal task, identifying its primary `lean_file`; imported helper files need no separate map unless they support another claimed result. Set optional `lake_executable` to the absolute direct installed Lake binary when it is not on PATH.

Use the compatibility entry point `scripts/lean_audit.py` on a prepared pinned Lake project (the maintained implementation is the sibling `discover-prove-math/scripts/lean_audit.py`; install both skills together for this gate) for a fresh declaration/type/axiom record. It does not rebuild imports, establish their source correspondence, or certify mathematical alignment. Rebuild relevant local imports from the frozen source state first; record toolchain, lockfiles, dependency revisions and local modifications. Missing or unrecognized mechanical output leaves formal verification unestablished. Do not upgrade a shared project's dependencies to repair an isolated task.

Each `alignment_review.json` records `reviewer`, `formalizer` (distinct identities), `verdict: "accept"`, `canonical_proof_sha256`, `lean_source_sha256`, `claim_map_sha256`, `coverage`, and a substantive `reason`; `stronger` requires `implication`. These are review attestations to be checked by the root, not self-authenticating proof certificates. A failed compile or unavailable library does not refute a mathematical claim.

See the primary [Lean proof-validation guidance](https://lean-lang.org/doc/reference/latest/ValidatingProofs/) and [axiom reference](https://lean-lang.org/doc/reference/latest/Axioms/); check the pinned version when behavior differs.

## Failed formalizations

A failed attempt is still useful evidence. Report:

- whether the failure is syntactic, library-related, or mathematical;
- the smallest unproved goal;
- whether the natural claim may be false or just difficult to formalize;
- which assumptions or definitions caused the mismatch;
- a recommended next attempt.

Do not silently delete failed Lean files.

## Critic interpretation

Lean results enter the critic consensus as follows:

- exact successful formalization: strong evidence for that bounded claim;
- partial formalization: evidence only for the mapped subclaim;
- failed proof with a concrete counterexample: fatal or major finding;
- failed proof without mathematical evidence: not itself a refutation;
- mismatch: process failure requiring correction before acceptance if Lean was mandatory.
