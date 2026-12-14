# Lean verification and mathematical alignment

## Choose a useful formal target

For TeX research articles and notes the default target is [all deductions after Section 0](../../formalize-lean-proof/references/section-zero.md). Use the guidance below to choose the order of work and any explicitly bounded task. Preserve the full target and record all missing connections.

Use Lean when an essential claim can be faithfully encoded with available foundations in a reasonable part of the task budget. Suitable targets often include algebraic identities, finite combinatorics, order arguments, exact recurrences, and analytic lemmas close to existing library definitions. Bounded means a tractable formal task, not necessarily a finite mathematical domain.

Record `planned`, `passed`, `failed`, `not_run`, or `unsuitable` per formal task, separately from the mathematical claim's status. A library gap is a formalization obstacle. If the user requires an end-to-end formal proof, ingredient checks and manual proof do not satisfy that requirement.

## Pin and inspect the environment

Prefer an existing Lean project and its exact `lean-toolchain`, Lake configuration, and dependency lockfile. Record actual Lean version, mathlib revision (if used), dirty local dependency edits, relevant options, and build commands. Do not run `lake update` or upgrade a shared project to make an isolated proof work. Use an isolated copy when incompatible changes are needed. Source review includes local imports and custom macros/tactics capable of altering declarations or trust.

Build the relevant imports from their pinned source state and record build logs before the final audit. A cached `.olean` is not by itself evidence that the accompanying source was checked. Preserve local module and dependency source hashes, and record the provenance/trust of prebuilt dependency artifacts. A claim's sources changing during verification invalidate the run.

The helper below re-elaborates the assigned source, but does not rebuild all imported modules or authenticate their source correspondence. That preparation and audit remains a separate prerequisite.

## Two independent checks

**Mechanical check.** Compile the actual source; resolve each named declaration; display its fully elaborated type and transitive axiom dependencies. Use `#check @Namespace.theoremName` and `#print axioms Namespace.theoremName`, with enough pretty-printing detail to inspect implicit parameters, typeclasses and universes.

Default ordinary classical-foundation allowance is `propext`, `Classical.choice`, and `Quot.sound`; a constructive contract may allow fewer. Reject `sorryAx`, custom result-assuming axioms, and undisclosed extra trust. Native evaluation may introduce `Lean.trustCompiler` or per-invocation native axioms depending on the toolchain. Inspect actual output; never assume a specific name is exhaustive. If extra trust is intentionally used, disclose and audit it separately; do not label it ordinary kernel-only evidence.

**Semantic check.** A reviewer other than the formalizer maps the elaborated proposition to the exact manuscript claim. Check definitions, quantifier order, types, universes, coercions, implicit/typeclass assumptions, parameter ranges, domains, exceptional cases, and every bridge from abstract library objects to the user's objects. Rule out vacuous assumptions, assuming the conclusion, empty substitute domains, and imported names mistaken for new results. No string comparison or successful compiler can establish this correspondence automatically.

Formal code can prove a correct theorem that is irrelevant to the requested mathematics. If the formal theorem is stronger, supply and independently audit the implication to the natural-language statement; a `stronger` label alone does not suffice.

## Run the bundled mechanical audit

From a prepared pinned Lake project, with a named theorem in a source file:

```bash
python3 <skill-dir>/scripts/lean_audit.py \
  --project /absolute/path/to/project \
  --file /absolute/path/to/project/Claims.lean \
  --declaration MyClaims.essentialLemma \
  --output /absolute/path/to/new-audit-directory \
  --lake /absolute/path/to/installed/toolchain/bin/lake \
  --timeout 60
```

Use `--help` for supported arguments and exact output names. Select an already installed toolchain; this helper does not install tools or repair dependency setups. Preserve its source hash, command/version logs, declaration/axiom output, report, and failures. Its success means only that the recorded mechanical audit passed its policy. It deliberately does not assert alignment, coverage, or theorem acceptance.

If this helper cannot represent a necessary declaration or environment, preserve its failed report and perform the equivalent explicit compiler/type/axiom procedure with a recorded justification. Never manufacture a helper result or edit its report into a pass.

## Claim map and alignment review

For each natural claim record:

- Stable claim ID/revision, exact statement, assumptions, manuscript location and proof-bundle hash.
- Lean file hash, exact fully qualified declaration, elaborated type, imports, local source/dependency manifest and toolchain/lock hashes.
- Natural-to-formal mappings for objects, definitions, assumptions and conclusion.
- Coverage: `exact`, `stronger`, `weaker`, `partial`, or `mismatch`.
- Mechanical audit command/report hashes, actual axiom dependencies and trust decision.
- Independent alignment reviewer, reviewed map/source hashes, findings and verdict.
- Manual bridges and exclusions, even when all encoded lemmas compile.

Only mechanically successful `exact` coverage, or `stronger` coverage with a checked implication, may verify that natural claim. Partial coverage attaches to a separate subclaim ID. A schema-valid report is a record, not an independent proof of its assertions.

## Failure and final reporting

Classify formal failures as syntax/type errors, missing library/infrastructure, resource exhaustion, semantic mismatch, disallowed trust, or a mathematically demonstrated contradiction. Preserve the smallest unfinished obligation. Only an actual checked counterexample or contradiction can refute the natural claim.

State coverage as a list and a count against the declared main claims, for example: “Two of seven propositions have matching compiled declarations; the gluing, properness, and geometric specialization steps remain manual.” Do not count generated helper lemmas as extra manuscript coverage or infer confidence percentages from counts.

## Primary references

Verified during skill maintenance on 2026-09-05; consult documentation for the project's pinned version when behavior differs:

- [Lean proof validation](https://lean-lang.org/doc/reference/latest/ValidatingProofs/): declaration dependency and trust checks.
- [Lean axioms](https://lean-lang.org/doc/reference/latest/Axioms/): conventional axioms, incomplete proofs, and native evaluation trust.
- [Lake](https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/Lake/): build/environment commands and dependency updates.
