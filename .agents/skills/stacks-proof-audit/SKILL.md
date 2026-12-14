---
name: stacks-proof-audit
description: Audit written algebraic geometry and commutative algebra proofs using exact Stacks Project statements and AxiomMath/Stacks or Mathlib declarations. Use for Stacks-supported proof checking, missing-hypothesis detection, and checking LaTeX arguments against Lean formalizations. Produce a claim-by-claim audit and run focused Lean checks when available. Distinguish source support, semantic correspondence, and executed formal verification; never certify prose merely because a cited theorem is formalized.
---

# Stacks Proof Audit

Check the mathematical argument the user actually supplied. Use the Stacks Project as a precise reference and its formalizations as executable support. Deliver the strongest justified conclusion and identify the exact remaining obligations.

Use this as the specialist source-and-application audit within an existing research, manuscript-review, or wiki task. Keep its claim IDs and controller. Use `formalize-lean-proof` for constructing or repairing the Lean wrapper, sharing the same target and evidence rather than starting a second audit. Read [integration.md](references/integration.md) when handing evidence between these workflows.

Keep the [source record](../maths-paper-wiki/references/source-records.md) current for each use, including the Stacks tag, clause, date or revision, any outside theorem's edition, section and label, and the declaration actually checked. Link corrections to the relevant proof and recurring paper wiki. Compare a research article's assumptions with [Section 0 and its Lean map](../formalize-lean-proof/references/section-zero.md). Report omissions in a review-only task. For a contested proof use the [continuing and fresh readings](../discover-prove-math/references/author-critic.md) adapted from [ETH SRI ProofCouncil](https://github.com/eth-sri/proof-council) within the authorised review.

## Resources

- Read [source-access.md](references/source-access.md) for primary sources, tag lookup, review tiers, version pinning, and observed website data access.
- Read [lean-checks.md](references/lean-checks.md) before running or describing a Lean check.
- Use the shared [mechanical Lean helper](../discover-prove-math/scripts/lean_audit.py) for a compatible prepared project; it collects evidence and does not decide manuscript alignment. The manual equivalent is documented in the Lean-checks reference.
- Use [audit-record.md](references/audit-record.md) for a claim ledger and report format.
- Run `python3 scripts/stacks_probe.py environment --repo /absolute/path/to/Stacks` to inspect a local checkout without building it; use its `tag` subcommand to locate candidate annotations. Resolve the script relative to this skill. Treat its output as retrieval evidence only.

## 1. Establish the target and capabilities

1. Read the complete theorem, proof, relevant definitions, and standing hypotheses. Preserve manuscript locations and the input version or hash. Prefer supplied LaTeX to reconstructed PDF mathematics.
2. State which theorem and proof segment are being audited. Use the existing brief. [Clarify](../discover-prove-math/references/steering.md#decisions-during-the-work) conflicting interpretations with the researcher or coordinator. Report a missing indispensable hypothesis promptly with the tag and exact consequence. Ask before adopting a strengthened hypothesis as a change of target.
3. Extract global hypotheses and material intermediate assertions. Assign stable identifiers such as C01 and C02; record hypotheses available at each location.
4. Identify actual capabilities: source browsing, local Stacks/Mathlib checkout, Lean/Lake, and any connected Lean executor. Do not invent an Axiom endpoint for submitting arbitrary proofs.
5. Default to a mathematical audit plus focused formal checks when supported. If Lean or a dependency is unavailable, complete the source audit and record the blocked execution. Never equate unavailable infrastructure or failed proof search with falsity.
6. Keep the submitted statement separate from proposed repairs. Do not silently add assumptions, weaken conclusions, or replace definitions to obtain a successful check.

## 2. Build a proof obligation graph

For each material inference, record the manuscript sentence, context, desired conclusion, and preceding claims used. Distinguish applications of library results, deductions between applications, new mathematical claims, changes of category/topology/base/definitions, and gluing/descent/local-to-global steps.

Keep dependencies acyclic unless a justified induction or other mathematical construction explains the cycle. Check that every hypothesis is stated or follows from earlier valid steps. A formal theorem assuming the disputed assertion is only a conditional check.

For substantial arguments, use an independent reviewer when available and authorized to inspect the extracted statement and hypothesis instantiations. Give source artifacts and the target, not an instruction to confirm the first reviewer's conclusion. After independent reports, have the auditor and author [address disagreements directly](../discover-prove-math/references/research-loop.md#radical-honesty-between-agents) with the exact clause, reply and recheck. If working alone, complete the audit and describe its actual review provenance. Agreement between agents supports review; it is not kernel evidence.

## 3. Retrieve exact results

1. Find original Stacks tags by mathematical statement. Read the full statement, required context, and definitions; inspect the proof when needed to establish applicability. Cite permanent tags, not only chapter numbers.
2. Compare current text with the source snapshot used by the formalization when versions differ. Stable tags identify items; they do not guarantee unchanged wording.
3. Resolve each tag to all relevant declarations and exact clauses. Inspect annotations and code, including Mathlib results. A tag can map to several declarations, a special case, a corrected statement, or a counterexample.
4. Record module, fully qualified declaration, revision, review tier, and coverage/status metadata. Distinguish `StacksCore`, `StacksFrontier`, and Mathlib provenance. Do not describe Frontier as human reviewed.
5. Treat statuses such as `CONDITIONAL`, `PARTIAL`, and `WRONG` as prompts for investigation. Read the actual statement, commentary, and corrections. Do not infer a false theorem or an incomplete Lean proof solely from a status label.
6. Prefer the most general directly applicable result. Do not add Noetherian hypotheses just because a familiar special case uses them.

## 4. Check three correspondences

Audit these separately:

1. Manuscript assertion to original Stacks result.
2. Original Stacks result to formal declaration and definitions.
3. Formal parameters and hypotheses to the manuscript's actual objects and established facts.

Record a parameter-substitution map and account for every hypothesis. Inspect implicit arguments, section parameters, typeclass instances, coercions, quantifiers, and relevant universe/smallness conventions. Read definitions behind suggestive names when their meaning matters.

Pay particular attention to:

- finite generation versus finite presentation; finite type versus locally finite type; finite versus quasi-finite;
- properness, separatedness, quasi-compactness, quasi-separatedness, and local versus global assertions;
- normality or integrality of the correct source/target; reduced versus integral schemes;
- schemes versus varieties, algebraic spaces, and stacks; representability where needed;
- base, field, characteristic, topology, and coefficients;
- underived versus derived pullback/tensor products; flatness or Tor-independence for base change;
- existence versus uniqueness/canonicity, objectwise results versus compatibility/naturality, and choices.

Check for vacuity or circularity. An assumed conclusion, inconsistent context, or trivialized predicate cannot justify the original argument. A stronger library theorem is useful only after explaining why it implies the needed assertion with the available hypotheses.

If an application fails, check whether another valid argument supplies the missing premise. Give a counterexample when clear and useful. Do not infer falsity from an absent library lemma or unsuccessful compilation.

## 5. Execute focused formal checks

Follow `references/lean-checks.md`. Freeze the target statement before constructing its proof. Import actual library definitions; write small named wrapper theorems for concrete applications or a connected segment of the argument.

Use exactly the hypotheses established in the manuscript. Expose extra unproved premises as named obligations and label the result conditional. Do not use `sorry`, `admit`, new axioms, kernel-check bypasses, or native-evaluation axioms to obtain the default accepted status.

Record checked source, complete theorem type, commands, exit codes, diagnostics, transitive axiom report, and dependency versions. A successful process exit is insufficient. Check the final wrapper's axiom dependencies, not just the library lemma's. Accept the default axiom policy only for a subset of `propext`, `Classical.choice`, and `Quot.sound`.

Do not start with a full Stacks build. Select needed modules and dependencies and reuse version-matched caches where available. Distinguish source compilation, imported artifacts, and independent proof-term rechecking. For publication-facing certificates, use the additional checking methods in the reference when supported and record what ran.

## 6. Assess the written argument as well as its conclusion

Follow material intermediate assertions and their intended dependencies. If a different formal proof establishes the conclusion but bypasses a manuscript gap, report both facts. Do not declare the written proof verified from the alternate proof alone.

Keep separate evidence dimensions:

- **Mathematics:** supported, gap, mismatch, counterexample, or unresolved.
- **Semantic correspondence:** reviewed by the current auditor, externally human reviewed, disputed, or not inspected; identify reviewer type and scope.
- **Formal evidence:** not run, declaration inspected, application checked, conditional check, or execution blocked/failed.
- **Provenance:** source/formal revisions and tier, runtime/dependencies, and checking method.

Reserve “the formalized argument was checked” for a connected proof with all relevant premises discharged under the stated axiom policy. State separately how correspondence with the manuscript was reviewed. Never turn checked citations into a whole-paper certificate or a misleading verification percentage.

## 7. Deliver the audit

Lead with the mathematical verdict and most consequential finding. Provide a compact table of claims, exact sources, obligations, semantic differences, and execution status. Explain difficult findings in ordinary mathematics and suggest the smallest justified repairs.

Supply Lean files and logs only for checks actually prepared; mark unexecuted code clearly. Preserve a structured evidence record for substantial audits. If a wiki update is requested, attach evidence to relevant claim pages; use the wiki skill for that task and avoid a blanket verified-page label.

Keep manuscript changes separate and reviewable. Save requested deliverables using the applicable artifact workflow. Do not contact maintainers, submit comments, open issues, or publish manuscripts without explicit authorization. A local audit needs no upstream contribution claim.
