---
name: formalize-lean-proof
description: "Formalise an informal proof in Lean, repair Lean proof code, or audit whether compiled declarations prove the intended theorem."
---

# Formalise a Lean proof

Develop a faithful formal proof of the requested statement. Reuse the existing pinned Lean project, definitions, conventions, and dependencies. This workflow handles construction, repair, and audit directly; it does not require a discovery programme.

For a new formalisation programme, use the [research interview and milestones](../discover-prove-math/references/steering.md). Share the intended theorem type in mathematical language, with its inputs and scope. Report which deductions now compile together and which comparison with the article remains open. If an additional premise, weaker conclusion or reduction in coverage seems necessary, explain the obstacle and ask for feedback before changing the agreed goal. Continue unaffected checks.

If an in-scope proof gap needs new mathematics, begin with [the three opening skills](../discover-prove-math/references/research-loop.md#before-a-sustained-proof) or reuse the existing trials. Compare candidate lemmas against the intended theorem type. Record failed attempts and their exact cause. Have the author and checker [address any mismatch directly](../discover-prove-math/references/research-loop.md#radical-honesty-between-agents) after independent checks.

For an audit-only request, inspect the supplied declarations and available evidence without creating a replacement proof or setting up a project unless the requested check needs it. A visible extra assumption can be reported from source inspection; keep that finding distinct from an executed compiler or axiom check.

For a TeX research article or note follow [Section 0 and the Lean proof](references/section-zero.md). Auto-formalise all subsequent deductions, including how lemmas combine. Map every input conjecture to an explicit parameter and every literature use to its [source, version and labelled passage](../maths-paper-wiki/references/source-records.md), declaration or disclosed outstanding dependency. Update the map as statements change. Check the exact inputs of a conditional result. A restricted audit or single-lemma request retains its stated scope.

## Statement and environment

Establish the exact informal statement and required coverage. Inspect `lean-toolchain`, Lake configuration, dependency lock, and relevant local library sources. Preserve supplied files and record missing prerequisites. Do not change the theorem, add a hypothesis, or update the shared toolchain merely to obtain a build. Use an isolated project for a new environment when needed and authorised; record its actual versions.

Search existing declarations before rebuilding standard theory. Map informal objects and quantifiers to Lean definitions. Check coercions, implicit assumptions, universes, domains, nonemptiness, and boundary cases. Resolve mathematical ambiguities before relying on the mapping downstream.

When the input is a Stacks-supported algebraic-geometry or commutative-algebra argument, use `stacks-proof-audit` for tag/clause lookup and source-to-formal applicability. Carry its hypothesis-discharge record into the wrapper and return the actual type/axiom evidence to the same claim. Prefer genuine Stacks/Mathlib definitions and exact pinned declarations; a lemma about abstract substitute predicates is not coverage of the geometric statement.

## Construct and repair

Build useful intermediate lemmas through compiler feedback. Compile affected modules with the project's pinned toolchain. Temporary holes are unfinished work; remove them from every dependency used to claim completed formal coverage. Do not discharge a missing theorem by adding it as an axiom or assumption. A declared parameter proves only the implication from that parameter.

If a library gap or unavailable compiler blocks progress, preserve the completed source, smallest remaining obligation, required prerequisites, and reproducible next command. Continue useful source-level work, but do not report a build or formal verification that was not run. A timeout or type error does not refute the mathematical statement.

## Verify the intended result

Read the shared [Lean verification protocol](../discover-prove-math/references/lean-verification.md) at final acceptance or when trust decisions arise. Use the installed [mechanical audit helper](../discover-prove-math/scripts/lean_audit.py) when available and compatible, without loading the discovery controller. It records evidence; it does not authenticate every imported prebuilt artifact or decide semantic correspondence.

If that resource is unavailable, perform equivalent checks: pin and record source and environment hashes; build the actual source; run `#check @Declaration` and `#print axioms Declaration` for each claimed declaration in that environment; preserve complete outputs; inspect transitive axioms and imported definitions; and compare the elaborated proposition with the exact informal claim. Ordinary foundations such as `propext`, `Classical.choice`, and `Quot.sound` must be distinguished from admissions, custom assumptions, or extra executable trust. Undisclosed `sorryAx`, an assumption supplying the target, or unapproved extra trust prevents completed acceptance.

Inspect the claim-to-declaration correspondence, including vacuity and missing bridges. A separate reviewer should check this alignment when independent acceptance is required and review is available and permitted; otherwise disclose its absence. Additional proof replay belongs at a justified acceptance or CI boundary, not automatically after every edit.

For revisions, follow the [ProofCouncil reading procedure](../discover-prove-math/references/author-critic.md) for correspondence. Retest known mismatches and let an authorised fresh reader compare the actual final types with the TeX. Keep the source of each imported definition, tactic-dependent check and library revision with the evidence.

## Deliver

Deliver Lean source, pinned environment information, reproducible commands, actual results, declaration-to-claim mapping, and remaining obligations. Distinguish exact coverage, a stronger statement with a proved implication, partial coverage, and mismatch. End-to-end formalisation is complete only when the requested theorem and required dependencies are covered under the stated trust policy. Compilation, mathematical truth, independent review, and formal coverage are separate statuses.
