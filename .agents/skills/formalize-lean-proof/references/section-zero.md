# Section 0 and the Lean proof

Use this for a TeX research note or article. The aim is a readable proof and a checked formal counterpart of every mathematical deduction after Section 0. A short note can have a very short Section 0. Keep build logs, coverage tables and discussion of agents in the companion files.

## State the inputs

After the abstract and an unnumbered introduction, use `\setcounter{section}{-1}` followed by `\section{Conventions and inputs}\label{sec:inputs}` in an ordinary article class. The next numbered section is 1. Check the actual class, PDF headings and links. Preserve established numbering by adapting the opening or using a visibly titled Section 0 with a stable anchor. Reuse an existing Section 0. If definitions require space, give a self-contained minimum here and develop the theory later.

- Fix the ambient objects, notation, base, coefficients, orientations, scope and standing hypotheses. Distinguish universally quantified hypotheses of a theorem from external assertions about a particular geometry.
- State **every input conjecture** used in the deductions, with a stable label, exact quantifiers, origin, precise scope and the conclusions that use it. Include unproved comparison or compatibility assumptions. If none are needed, say so. A conjecture proposed as an outlook and used nowhere in a proof is not an input.
- Identify established results separately, with exact [sources and clauses](../../maths-paper-wiki/references/source-records.md). Group recurring imports here and cite each at use. Keep unchecked sources and missing steps visible. An absent Lean library lemma is a formal gap. An inaccessible paper is an unchecked citation. Neither changes by itself into a mathematical conjecture.
- Do not move the target, an equivalent assertion or an unproved new step into Section 0 to pass a check. Keep an open step open. If a conditional variant is useful, state and prove the actual implication and identify its relation to the original question. Name its assumptions in the introduction and at every dependent main result. Remove a discharged input and update all uses.

## Auto-formalise the deductions

1. Starting with the final theorem, trace dependencies back to the precise inputs. Map each TeX label, definition, substantive unlabelled transition, case and final assembly to the intended Lean statement and its dependencies. Include claims announced in the introduction and arguments in appendices. Prove any mathematical deduction hidden among the preliminaries too.
2. Work forward in dependency order. Generate real Lean declarations, run them in the pinned project, inspect diagnostics, repair and rerun. Use faithful definitions and prove any translation. Pass a conjecture as an explicit parameter only to dependent statements. Check there is no stronger hidden premise in local instances or structures, inconsistent context or assumption equivalent to the conclusion.
3. For an established input, use a checked library declaration and prove the specialisation, or formalise it from valid foundations. If its exact formalisation is unavailable, a typed parameter can isolate the remaining deduction. Match it to the source and separately record this unformalised import. Even a journal theorem needs a declaration or a disclosed parameter. Do not add axioms, admit holes or assume the new argument. A novel step needs a full written proof even when a tactic succeeds.
4. Build the connected argument. For each mapped claim inspect `#check @Name`, `#print axioms Name`, the definitions and the actual application. Axiom lists do not reveal extra hypotheses in the type. Confirm hypotheses, quantifiers, direction and conclusion against the manuscript. Preserve the command, revision, locks, outputs and any nonstandard trust. Rerun affected work when a source, formula, definition or dependency changes. See [the verification protocol](../../discover-prove-math/references/lean-verification.md).

## Report the boundary

In the project record map **TeX label → input labels and source locators → Lean module, name and full type → execution and axioms → correspondence and remaining work**. Keep the mathematical verdict separate from this map.

- A checked implication from conjectures remains conditional on them.
- If all deductions compile with exact literature parameters, report *checked relative to the listed imports* and identify which still lack Lean proofs. An unconditional written theorem can have relative formal coverage.
- Reserve *end-to-end checked* for a faithful connected proof with every required dependency actually checked under the disclosed foundations. Otherwise list the first missing implication, unchecked claims and smallest next command or lemma. Continue independent work on other claims. Never report selected milestones as the full article.

## A small example

The [one-page note](../examples/localisation/Recovery.tex) and [Lean source](../examples/localisation/Recovery.lean) generalise the [Labyrinth kernel calculation](../../labyrinth-exploration/examples/equivariant-pushforward/kernel.tex) from powers of one element to a multiplicative set. No conjecture is needed. The condition $sT=0$ belongs to the corollary. In an application asserting this vanishing for a particular virtual class module without proof, state that assertion as an input if agreed, and qualify the application.

| TeX | Lean in namespace `Recovery` | Meaning |
| --- | --- | --- |
| Section 0, $T$ and `eq:fractions` | `T`, `zero_iff` | Membership by annihilator, compared with `LocalizedModule.mem_ker_mkLinearMap_iff` |
| `thm:kernel` | `joint_kernel` | Both directions, with divisibility expressed by an explicit witness |
| `cor:recover` | `recover` | Applies the theorem with the annihilation hypothesis displayed |

Tested with Lean 4.35.0 and [Mathlib at 56a0058, LocalizedModule.Basic](https://github.com/leanprover-community/mathlib4/blob/56a005855ea17e0b0958f73ec801ae140b0a1679/Mathlib/Algebra/Module/LocalizedModule/Basic.lean#L1395-L1397). In a compatible prepared project use `lake env lean /absolute/path/to/Recovery.lean`. Compare the three types and axiom lists with the note. The example leaves geometric vanishing to the application.

## A conditional example

[Three contact orders](../examples/interpolation/Reflection.tex) and [its Lean proof](../examples/interpolation/Reflection.lean) use the same environment. Section 0 names a model conjecture (P) about a chosen sequence. The local plane paper in the introduction motivates the question. Its geometric theorem is not a premise of this algebraic argument.

| TeX | Lean in namespace `Reflection` | Role |
| --- | --- | --- |
| `eq:input` | `u`, `Cubic` | Formula (P) as a predicate. Its instances require proof or an explicit hypothesis. |
| `thm:sum` | `sum` | The symmetric sum is determined, given (P). |
| `eq:ambiguity` | `shifted`, `preserves`, `changes` | The new sequence has the same bound and samples, with specified shifts at the endpoints. |
| `prop:loss` | `loss` | For every sequence satisfying (P), another one exists with the same samples and both endpoints different. |

Verify the exact premise `Cubic w` on `sum` and `loss`. If a proposed input is equivalent to the research target, identify and prove the equivalence where possible. Report that as a reformulation. An implication under that input cannot settle the original target.
