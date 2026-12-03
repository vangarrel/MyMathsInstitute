# Focused Lean checks

## Prepare the target

Read pinned build configuration and relevant project instructions. Use a dedicated module or compatible audit project; preserve existing work. Record actual toolchain, locked dependencies, and local changes. Do not substitute a different Mathlib version for convenience.

For construction or repair, use `formalize-lean-proof` with this audit's exact target, parameter substitutions, and hypothesis-discharge record. Its shared [Lean verification protocol](../../discover-prove-math/references/lean-verification.md) also applies. Keep one declaration-to-claim map; do not treat source retrieval as an executed check.

Use the smallest suitable imports. Axiom's README reports about 63,000 modules and an expensive full build; its cache command downloads Mathlib artifacts, not necessarily Stacks artifacts. Recheck cache support. Missing infrastructure narrows the outcome to source/semantic review without preventing useful mathematics.

State the mathematical target and formal translation before constructing the proof. Make manuscript hypotheses visible and identify earlier claims supplying every premise. Distinguish checking one library application from formalizing the main theorem.

## Inspect statements and definitions

Use resolved declaration names. This pattern assumes a real audit declaration named `ProofAudit.step_3`:

```lean
set_option pp.all true in
#check @ProofAudit.step_3

#print axioms ProofAudit.step_3
```

Inspect the complete type, implicit instances, and relevant definitions. Use `#print` on particular definitions where necessary. Type printing does not itself certify mathematical meaning. Prefer named theorems to anonymous examples so that axiom reports identify the actual result.

Do not assume the conclusion as a new hypothesis, conceal a new premise in an instance, or weaken a definition until the claim is trivial.

## Compile the actual source

For a correctly configured audit module, Lean's official guide describes:

```bash
lake build +Audit.Proof
```

`Audit.Proof` must be the actual module supported by the project's Lake configuration; it is not a built-in Axiom module. Configure an audit library/module if needed. After building required imports, `lake env lean Audit/Proof.lean` can also typecheck the actual file. Record which command ran and distinguish typechecking from producing and rechecking compiled artifacts.

Capture stdout, stderr, exit status, and diagnostics. Zero exit status alone is insufficient: Lean can accept unfinished proofs through `sorry` with warnings. Do not suppress warnings to make a check look clean.

On a prepared compatible project, the shared [lean_audit.py](../../discover-prove-math/scripts/lean_audit.py) re-elaborates a source file and captures named types and transitive axioms under the same default policy. Resolve it relative to this skill and pass the actual wrapper declaration, not only the cited library lemma. Preserve its complete report and hashes. The helper does not build or authenticate imported dependencies. If it cannot represent the environment or declaration, use the explicit commands above and preserve equivalent evidence; never relabel a failed helper run as passed.

Run `#print axioms` on the final wrapper and each independently claimed intermediate result. It reports transitive dependencies. Text searches for `sorry`, `admit`, or `axiom` are useful triage, not a substitute.

Accept the default axiom policy only for a subset of:

```text
propext
Classical.choice
Quot.sound
```

An empty set is acceptable. `sorryAx` signals an incomplete dependency. Custom/native-evaluation axioms require a separately identified trust policy and cannot receive the default accepted status. Missing or unrecognized axiom output is unknown evidence, never an empty list.

## Conditional checks

A proof of `H1 → H2 → C` establishes the implication. It establishes the manuscript's conclusion only if both premises are available there. If H2 is the disputed assertion, preserve it as an open obligation. Ordinary stated assumptions of the manuscript are not gaps; unsupported assumptions added for a formal proof are.

Reconcile assumptions at the final declaration. Check that a section variable or inferred instance did not silently change the quantified theorem.

## Additional term validation

Where supported and warranted, build the module and use `lean4checker --fresh` with the actual module/environment following the pinned toolchain documentation. Record whether dependencies were rechecked or trusted.

For a high-assurance final certificate, the official guide also describes a separately trusted challenge statement checked with `lake comparator` and external checkers. Check availability and version-specific syntax before running it. Treat this as an advanced option, not a reason to block an ordinary audit or silently install a large toolchain.

Primary guide: https://lean-lang.org/doc/reference/latest/ValidatingProofs/ . Use version-appropriate documentation when commands differ. Checking a proof term does not eliminate the need to review its statement's meaning.

## Precise reports

Use statements such as:

- “The declaration was inspected; Lean was not run in this session.”
- “The application compiled, its printed type matched the formal target, and its transitive axioms met the recorded policy. Correspondence with the manuscript was reviewed separately.”
- “The implication was checked conditional on C07; C07 remains unproved in the manuscript.”
- “A separate formal proof establishes the conclusion, but the submitted argument still has the following gap.”

Do not claim a rebuild of imported libraries when using compiled artifacts, a proof-term recheck when only compilation ran, or whole-manuscript correctness from one checked application.
