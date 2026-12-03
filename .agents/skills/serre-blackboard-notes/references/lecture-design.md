# Designing the lecture and reviewing its mathematics

This is an authoring protocol, not a historical description. Use it with the compact entrypoint. Adapt the amount of bookkeeping to the size of the assignment.

## 1. Choose what the listener should retain

Write one sentence completing: "After the lecture, a student should be able to explain why ..." Add the exact theorem separately. A learner may understand the mechanism without knowing every technical proof, but should know where the unproved input lies.

Choose an entry object that the audience can manipulate: a finite group action, a polynomial, a covering, a small matrix, or a first nontrivial example. Ask a question about it. Introduce abstractions only when they resolve a difficulty or express a pattern already encountered. A necessary preliminary definition can precede the example.

For an M2 course, do not equate familiarity with algebraic geometry with knowledge of sites, derived functors, spectral sequences, or Galois categories. State exactly which are assumed. An audience label is not a prerequisite list.

## 2. Establish a dependency chain

Make a small working table before drafting:

| Claim | Exact conditions | Depends on | Treatment | Checked source |
|---|---|---|---|---|
| Target theorem | All restrictions, including exceptional cases | Lemmas A and B | Outline | Edition, section, locator |
| Lemma A | Conditions needed at its actual use | A definition and a construction | Full proof | Verified source or proof here |
| Lemma B | Conditions needed at its actual use | A substantial external theorem | Quoted | Exact external locator |

Keep the chain acyclic. Replace a chain of unnamed appeals to "standard theory" by one accurately stated input when possible. Keep source provenance separate from proof treatment: an original explanatory example can be fully proved; a classical theorem can be quoted without proof.

When a source is more general than needed, specialize explicitly. When it is less general, do not silently promote its conclusion. When definitions differ, give the dictionary rather than silently replacing symbols. The cleanest presentation must still prove the actual requested statement.

A quoted deep theorem may legitimately shorten the talk. State its content in the form actually used, indicate that it is not proved, and show how it supplies the needed implication. An appendix is a destination for a proof, not a substitute for stating its result.

## 3. Select proofs by what they teach

A useful proof outline has three parts: the reduction, the difficult input, and the deduction. Include enough formulas that the listener can see how the input applies. Do not give the easy preliminary lemmas in full and conceal the only difficult one.

Use the complete proof of a special case when it reveals the method. Explain separately what fails or changes in general. Do not present a sketch of the general case as though the complete special-case proof already established it.

Use "Proof" when the argument is complete relative to explicit prerequisites and cited inputs. Use "Proof idea" or "Outline" otherwise, and identify the omitted step. A complete deduction from an explicitly quoted theorem can have a proof-ending symbol; an unfilled gap cannot.

## 4. Design a board sequence, not pages to read aloud

For each block, record what is written, what is said, what remains visible, and the next dependency. A mathematical display may occupy little paper but take several minutes to write and explain. A dense commutative diagram may require more time than several paragraphs.

With multiple boards, consider retaining the standing assumptions and target statement while using another region for calculations. With one board, plan to rewrite the essential data at transitions. Do not assume a physical room layout that the user has not supplied.

For a 60-minute introductory lecture, a **starting heuristic**, not a quota, is:

| Minutes | Function |
|---|---|
| 0-8 | Entry question and a usable example |
| 8-20 | Necessary definitions and precise target |
| 20-40 | Construction, proof, or main mechanism |
| 40-50 | Application and a relevant boundary case |
| 50-55 | Return to the question and recap |
| 55-60 | Questions or reserve |

Move questions earlier when the audience is interactive. Do not make the final recap the only place where the theorem is stated. In a two-lecture unit, the first lecture needs its own conclusion, not merely half of a long list of definitions.

A shorter route must still be honest: quote a lemma and retain its application, or omit an independent application. Never silently remove a hypothesis, a necessary definition, or the only explanation of the central construction.

## 5. Rewrite examples

### A. Replace a slogan by a mechanism

Weak: "By averaging, every subrepresentation has an invariant complement."

Better board text: fix a finite group, a field in which its order is invertible, a representation, and an invariant subspace. Choose a linear projection onto that subspace; write its conjugation average. Verify the restriction and equivariance identities, and take the kernel.

Better oral text: explain that an arbitrary projection need not respect the symmetry; the averaging operation corrects that defect.

The executable example in `assets/lecture-template.tex` develops this short argument. The explanation does not substitute for the hypothesis on the characteristic.

### B. Repair an unsupported exact value

Weak: "The preceding vanishing proves that the dimension equals d."

Better: state that the vanishing proves an upper bound. Name a nonzero degree-d class, with its coefficient object, to obtain the lower bound. If the class is unavailable, assert only the bound. This is a logical audit pattern; it is not specific to a particular cohomology theory.

### C. Expose an unproved input

Weak: "The remaining lemma is standard; the theorem follows."

Better: state the lemma, give its exact source and hypotheses, and explicitly quote it without proof. Write the application that yields the theorem. Put the optional full argument in an appendix only when it is available and relevant.

### D. Do not confuse presentation order with truth

When simplifying an existing draft, retain a list of changed statements. A stylistic edit can alter scope by deleting "finite", changing "some" to "every", or replacing a chosen isomorphism by a canonical one. Review the revised statements independently of the surrounding prose.

## 6. Final manual audit

**Mathematics.** Test zero objects, trivial groups, smallest dimensions, and exceptional characteristics where relevant. Check existence versus uniqueness, implication directions, coefficient categories, and uniformity. Check every transition between geometric and group-theoretic invariants. Do not assert a comparison isomorphism merely because both sides have similar notation.

**Sources.** Confirm the source really contains the stated claim and not only a weaker version. Verify locators. Label supplements and conjectural inputs. Keep the bibliography usable without the original chat.

**Teaching.** Read as the stated audience. For each new notation, locate its definition. For each important formula, identify the sentence explaining its role. Prefer one comprehensible route to several alternatives announced but not explained.

**Board version.** Remove oral comments, delivery cues, and appendices. Check that all remaining statements are well-formed and all references resolve. Avoid "as explained above" when the explanation has disappeared. Put only unnumbered explanatory prose in optional oral blocks.

**Time and layout.** Check that the time ranges add up. Leave a cut plan. Inspect every rendered page for broken displays, isolated headings, tiny text, and overflow. Do not infer live timing from a successful PDF build. Report the actual checks performed, not an overall guarantee of correctness.
