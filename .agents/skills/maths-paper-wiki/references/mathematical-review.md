# Mathematical reading and review

Use this guide to expose the paper's ideas and argument, then review the mathematical claims made by the wiki.
Use [wiki-format.md](wiki-format.md) for the output structure and evidence fields.

## Contents

- [Recover the exact statements](#recover-the-exact-statements)
- [Check each substantial application](#check-each-substantial-application)
- [Represent proof dependencies](#represent-proof-dependencies)
- [Explain the mathematical ideas](#explain-the-mathematical-ideas)
- [Record evidence and review independently](#record-evidence-and-review-independently)
- [Check examples and computations](#check-examples-and-computations)
- [Worked illustration: local estimates and a uniform bound](#worked-illustration-local-estimates-and-a-uniform-bound)
- [Answer questions and maintain the wiki](#answer-questions-and-maintain-the-wiki)
- [Ask final quality questions](#ask-final-quality-questions)

## Recover the exact statements

- Read the introduction, standing conventions, and surrounding section before extracting a main result.
- Preserve the mathematical content of the statement, including every quantifier, parameter range, and exception.
- Retain distinctions such as existence versus uniqueness, generic versus arbitrary, and pointwise versus uniform choices.
- Track whether choices depend on a parameter; preserve the order of quantifiers when explaining the result.
- Give the source version and a precise locator; preserve equation labels and local numbering where available.
- Attach assumptions inherited from the introduction, section, or earlier construction to the affected statement.
- Record each assumption's scope, its source, and the proof steps that use it; leave uncertain uses unresolved.
- Keep local notation scoped: distinguish reused letters, coefficient rings, base fields, and different meanings of a named object.
- Preserve distinctions between objects, their isomorphism classes, numerical invariants, and representatives chosen for calculation.
- Expand notation for the reader without silently strengthening the statement or changing conventions.
- Identify conditional results, conjectures, examples, and author speculation before connecting them to conclusions.
- Describe a theorem as asserted or proved in the source without implying that the wiki has independently verified it.

## Check each substantial application

- Break a difficult proof into a few substantial steps, each with a precise intermediate conclusion.
- For each step, identify the available objects, hypotheses, invoked result, and conclusion obtained.
- Read an external theorem in its actual source when the application is central or its scope is uncertain.
- Match the cited version and theorem number; do not reconstruct an unavailable statement from its title or reputation.
- When access fails, record the exact unverified reference and the proposition needed from it; continue the parts that remain supported.
- Write down substitutions between the cited theorem's objects and the paper's objects.
- Check category, variance, normalization, sign, coefficient, and base-change conventions where they affect this substitution.
- Explain how each required hypothesis follows from a cited assumption, construction, or earlier result.
- Keep jointly required hypotheses together; do not treat one incoming dependency as sufficient for a whole application.
- Identify any extra compatibility needed to combine results, such as an identification of spaces or matching choices.
- Examine limiting operations, extensions across boundaries, and exchanges of quantifiers when these carry the argument.
- Locate a difficulty at its earliest unsupported inference and state the precise mathematical question it creates.
- Expand routine details only when they resolve that difficulty or help the intended reader understand the key mechanism.

## Represent proof dependencies

- Separate conceptual prerequisites, definitional references, and actual uses inside an argument.
- For a proof edge, record its destination step, its role, the source locator, and the assumptions under which it applies.
- Label a dependency inferred by the assistant separately from an explicit invocation by the authors.
- Preserve conjunctions: represent “A and B establish C” as one joint application or an explicit intermediate step.
- Preserve alternative arguments as distinct routes; avoid turning alternatives into a demand to prove everything on both routes.
- Describe dependencies relative to the displayed proof; avoid asserting that every possible proof must use them.
- Distinguish “this proof uses hypothesis H” from “H is necessary for the theorem.”
- Assert necessity only with an argument or a verified counterexample to the theorem with H removed.
- Inspect apparent cycles before judging circularity: examine induction indices, stages of simultaneous constructions, and equivalence proofs.
- For induction, identify the base cases, well-founded ordering, and strictly earlier cases used at each step.
- Preserve a suspected circular argument as an unresolved issue until its actual inference pattern is established.
- Keep an alternative proof or repair proposed by the assistant outside the reconstruction of the authors' proof.
- Show only the part of the dependency structure needed for the current explanation; link to deeper detail.

## Explain the mathematical ideas

- Write for a mature mathematician outside the subfield unless the user specifies another audience.
- Begin with a short overview: the problem, the main result, the key construction, and the principal obstacle overcome.
- Introduce specialized objects through their mathematical role before giving the full technical definition.
- Use one running model or geometric picture to connect definitions, intermediate results, and the main theorem.
- Check that the running model actually satisfies the hypotheses; say explicitly when it illustrates only part of the situation.
- Explain why the key construction is natural and what it makes possible that was previously unavailable.
- At difficult steps, supply the conceptual mechanism before the detailed calculation or diagram chase.
- Identify existence, independence of choices, and compatibility issues when they are essential to a construction.
- Separate geometric intuition or analogy from the argument that establishes the claim.
- Provide a short path to the main idea and a deeper path through the proof; preserve links to the source order.
- Make pages around meaningful questions and reusable concepts; keep routine lemmas together when separate pages add no value.
- Avoid producing a large collection of thin pages or a graph whose density conceals the main argument.

## Record evidence and review independently

Keep source attribution separate from review status. Use these distinctions in the format's evidence fields:

| Distinction | Record |
| --- | --- |
| Source assertion | Exact source location and whether the authors state a result, assumption, or conjecture. |
| Source argument | Location of the supplied proof or the external result invoked. |
| Assistant reconstruction | Added steps and the sources or reasoning supporting them. |
| Reviewed argument | The particular steps reviewed, evidence examined, and remaining limitations. |
| Unverified dependency | The required statement or hypothesis whose justification has not been checked. |
| Demonstrated error | The precise invalid inference or false claim, together with evidence establishing the problem. |

- Treat an unexplained passage, inaccessible reference, or unsuccessful reconstruction as unresolved reading work initially.
- Before reporting a proof gap, inspect standing assumptions, nearby arguments, cited results, and the intended mathematical meaning.
- Distinguish a missing justification in the inspected argument from a demonstrably false intermediate assertion.
- Establish a claimed invalid inference with a counterexample, incompatible hypotheses, or another explicit mathematical obstruction.
- Explain why a demonstrated proof error need not make the theorem false; keep any proposed repair separately identified.
- Delegate independent review when agents are available and a second pass can improve a central argument.
- Give reviewers the source passages, relevant references, and proposed wiki pages; request their own reconstruction of critical applications.
- Assign distinct tasks: recover statement scopes; check key theorem applications; inspect examples and the conceptual explanation.
- Avoid supplying the expected verdict or asking reviewers merely to confirm the writer's conclusion.
- Require objections and confirmations to identify an exact step and supporting evidence; reconcile disagreements by returning to the mathematics.
- Record agent review as review, never as a formal certificate or a guarantee obtained by agreement among agents.
- Use formal checking when available and useful; report only statements actually checked, including admitted steps and translation assumptions.
- Do not make full formalization a prerequisite for an informative mathematical wiki.

## Check examples and computations

- Verify all hypotheses of a claimed example, including inherited assumptions and boundary cases relevant to its use.
- For a nonexample, identify the failed hypothesis and check the claimed failure of the conclusion.
- Distinguish examples taken from the paper from examples or counterexamples supplied by the assistant.
- Preserve exact arithmetic when the claim is exact; state numerical tolerances and their limited evidential role when approximation is used.
- Describe finite calculations as finite evidence unless a proved reduction makes them sufficient for the general statement.
- To infer a global identity from finitely many coefficients, supply the actual uniqueness result, degree bound, recurrence, or other reduction and check its hypotheses.
- If a computational certificate proves a claim, identify the certificate, the verified property, and the scope of that proof.
- Do not describe matching tables or successful sample computations as verification of a general comparison theorem.

## Worked illustration: local estimates and a uniform bound

Use this self-contained illustration to distinguish pointwise information from a uniform conclusion; do not attribute it to an input paper.

**Claim.** Let K be a nonempty compact space and let f: K → (0, ∞) be continuous. Then some ε > 0 satisfies f(x) ≥ ε for every x ∈ K.

1. Fix x. Use continuity and f(x) > 0 to choose a neighborhood Uₓ on which f(y) > f(x)/2.
2. Use compactness to choose a finite subcover Uₓ₁, …, Uₓₘ of K.
3. Set ε = minᵢ f(xᵢ)/2 > 0; use the subcover to obtain the required bound for every y ∈ K.

Explain the key idea: compactness reduces infinitely many local estimates to finitely many, whose positive constants have a positive minimum.
Record continuity and positivity together at Step 1, compactness at Step 2, and the finite subcover together with all its estimates at Step 3.
Do not replace “for each x, choose a local bound” by “choose a common bound” before Step 3.
Check the failure without compactness using K = (0, 1] and f(x) = x.
Check the failure without continuity using K = [0, 1], f(0) = 1, and f(x) = x for x > 0.
Use these explicit failures to justify necessity in this illustrative theorem; do not infer necessity merely from the displayed proof's dependencies.

## Answer questions and maintain the wiki

- Locate the reader's question at a definition, construction, proof step, assumption, or reference before expanding the wiki.
- Answer the mathematical question first, then improve the relevant explanation or dependency record when updating the wiki is authorized.
- Keep reviewed source material, assistant reconstructions, alternative arguments, and reader contributions identifiable after each update.
- Preserve user edits; inspect existing content and reconcile changes without replacing their work with regenerated pages.
- When the paper changes, record the new version, remap affected source anchors, and compare statements and arguments.
- Invalidate review status for changed claims and affected downstream applications; retain unaffected evidence with its original scope.
- Recheck assumptions and substitutions when an upstream result changes, even if the downstream prose remains identical.
- Preserve unresolved questions and explain when new evidence resolves them; do not silently rewrite the historical source attribution.

## Ask final quality questions

- Can the intended reader state the main result, its scope, and its central idea after reading the overview?
- Can the reader explain the difficult mechanism using the running model, then find the exact argument?
- Does every important proof dependency identify what is used, where, and under which hypotheses?
- Can the reader distinguish the authors' mathematics from reconstructed details, finite evidence, and open questions?
- Have the remaining uncertainties been stated precisely enough to guide the next mathematical check?
