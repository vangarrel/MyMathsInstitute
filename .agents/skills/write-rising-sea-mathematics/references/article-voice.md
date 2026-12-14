# Article Voice and Architecture

## Core voice

Write original mathematics for a reader who knows the field but has not seen the argument. Use the collaborative papers below as examples of how to state a result early and make the geometry of a proof visible. Let the subject determine the order and pace.

Give a precise statement once enough language is available, explain the organizing idea, and then build the machinery in the order the argument requires. Neither concision nor structural ambition licenses an omitted argument.

- Be concise without compressing a nontrivial logical step into an adjective.
- Prefer direct declarative prose: “We prove,” “The obstruction is,” “The map factors.”
- Motivate definitions by the role they play in the proof.
- Use exact mathematical distinctions even when nearby objects have similar numerical invariants.
- Explain a new perspective before deploying its machinery.
- Let notation carry detail; let prose carry mechanism.
- Use connected paragraphs, each with a mathematical purpose; introduce a display by explaining what it expresses and follow it by the inference it enables.
- Choose descriptive section titles and theorem names that reveal the role of the result. Use numbered proof steps only when they clarify genuine divisions in the argument.

Avoid inflated novelty claims, vague promises, repeated summaries, and ceremonial transitions. Avoid calling an argument “elegant” or “conceptual”; make the argument demonstrate those qualities.

## Outline before drafting

Begin substantive writing with a concise outline of the exposition: the target, central idea, intermediate results, dependencies, and final deduction. Then continue drafting without treating the outline as an approval gate. A narrow revision needs only an outline of the affected argument; preserve the user's requested scope. If only the finished artifact is requested, include the mathematical outline in that artifact instead of giving a separate process report.

For a paper, settle the theorem hierarchy and section roles before writing continuous prose. For a proof, identify the decisive observation and the chain of implications before writing the calculation or construction. If a necessary implication is unknown, record it as an open obligation and present the route as a strategy.

## Introduction as a mathematical guide

After the abstract, introduce the question in language a neighbouring mathematician can use. Let the following questions guide continuous prose. A short note can answer several at once.

1. **What is the problem?** Give the objects, the smallest example that exposes the difficulty and the reason a solution matters. Define the notation needed for the first theorem.
2. **What do we prove?** State the main results early with ranges, hypotheses and any dependence on Section 0. If a technical definition must wait, give a faithful special formulation now and refer to the exact general statement.
3. **What was known?** Compare the closest results by author, version, section and labelled statement. Say which part is inherited, which assumption or conclusion differs, and where the old method stops. Credit known ideas even when the proof is new.
4. **What makes the proof work?** Explain the new idea, why the key construction is natural and which obstacle it resolves. Give a proof sketch tracing actual deductions, with a key formula or diagram if it carries the argument. For several results identify the common input and where their proofs diverge.
5. **What becomes understandable?** Give a consequence, earlier coincidence now explained, or calculation the reader can repeat. End with an outlook tied to a genuine remaining obstruction, a sharp question or a testable extension. Distinguish expectation from theorem.

An organizational paragraph may follow the mathematical outline. Merely saying that one section gives definitions and another proves the theorem does not explain the argument. Equally, a formula without an explanation of its role is not a proof outline.

Present the strongest unconditional theorem first. If the motivating statement is conditional, say so in the introduction and isolate the hypothesis.

Keep the introduction proportionate to the mathematics. Reserve technical setup, secondary generalizations, and extended calculations for later sections when the reader can understand the strategy without them. After finishing the proof, rewrite the introduction so that its promised route, scope, and dependencies match the final argument.

## Section and proof architecture

Open each substantive section by explaining the intermediate objective, the input already available, and how its result will be used. Motivate a definition or construction before presenting its technical data. Introduce a lemma by explaining the obstacle it resolves or the reduction it enables. Order the material by logical dependencies; split a preliminary result if that removes a forward reference or apparent circularity.

Always open a proof or informal argument with its mechanism before executing the details. A long proof should identify its main reductions and how they fit together, followed by named steps or lemmas when useful. A short proof needs only an opening sentence identifying its decisive observation. For a one-line deduction, that observation can be the opening clause of the proof itself. This applies to lemma proofs and example calculations as well as main theorems.

A useful outline identifies the actual mathematical work. For instance, in a gluing argument it could explain that local constructions give candidates, a uniqueness result makes them agree on overlaps, and descent produces the global object, with any further independence-of-choices claim verified separately. Name the relevant hypotheses and supporting results. Use this pattern only when it describes the real proof; other arguments should expose their own induction, estimate, reduction, or construction.

Avoid a bare announcement such as “The proof has three steps.” State what the steps establish and why together they suffice. Give different levels of information in the introduction, section openings, and proof openings so that each prepares the reader for the details immediately ahead. Close each stage with the precise result now available, and close the proof with the deduction of the theorem.

## How much to prove

An introduction can sketch the entire strategy. In the body, a standard argument may be sketched if a checked reference supplies the omitted proof at this generality. State the precise input and give the substitution, hypotheses, convention changes and resulting inference. A direct elementary derivation can be clearer than importing a theorem. A familiar name alone gives no way to check a delicate step.

Write out every new argument, including the apparently small change that makes a known proof apply here. For example, if a comparison theorem handles proper maps but our source is open, identify the support and prove the required properness, or supply another argument. Saying that the proof is the same leaves precisely this step to the reader. Supply the gluing, signs, multiplicities, endpoint cases and independence of choices wherever the proof needs them. If a step remains open, isolate it and qualify every dependent statement.

**Example of the change of emphasis.** Instead of reporting that a computation agrees to high order, explain why any finite computation could suffice. In the local plane example of [van Garrel and Siebert, arXiv:2610.04252v1, §1, (1.1) and Theorem A](https://arxiv.org/html/2610.04252v1#S1), the signed wall coefficient in positive degree $d$ extends to a polynomial of degree at most $2d-2$. Its values at $2d-1$ positive orders determine it, since the difference of two candidates would have more roots than its degree. The geometric content is the bound and the identification of the value at zero with $dN_d$. In another geometry, give the full argument for both assertions before using this deduction.

**Check the proof as a reader.** Reconstruct the difficult step from the displayed definitions and cited passages. Then read backwards from the conclusion and account for each premise. Verify the two readings agree on quantifiers and scope. Keep technical details in a named lemma or appendix when they would interrupt the idea. Include a precise pointer and prove that the lemma applies.

## Definitions and notation

- Define every moduli space by objects, morphisms/equivalence, stability, numerical class, and ambient category when these matter.
- Define every invariant with its cohomology theory, shifts, signs, grading variable, and normalization.
- Distinguish a curve class, dimension vector, Chern character, and Euler characteristic even when a correspondence relates them.
- State the base field and coefficient field when not automatic.
- Preserve notation from source files unless it is inconsistent or actively obscures the proof.
- Introduce macros for repeated operators and categories, but avoid private shorthand that makes the paper hard to read.

## Theorem hierarchy

Use:

- `definition` for mathematical data;
- `lemma` for reusable local steps;
- `proposition` for substantive intermediate results;
- `theorem` for the main proved result;
- `corollary` only when deduction is genuinely short;
- `conjecture` for an unproved mathematical assertion;
- `remark` for context or interpretation;
- a visually distinct warning only for a subtle convention or invalid inference likely to mislead the reader.

Do not create a theorem environment around evidence. Use an `example`, `calculation`, or clearly labeled evidence paragraph.

## Tables and diagrams

Use tables for exact normalisations and case comparisons. Keep internal review records outside the paper. Use diagrams only when commutativity, functoriality, support, or a sequence of spaces is central. Every arrow must be defined in the surrounding text.

## Examples

Choose examples that stress the theorem:

- the smallest nontrivial rank or degree;
- a boundary case where a hypothesis is necessary;
- an explicit normalization or sign check;
- a case with singularities or semistability if the theorem allows them.

Explain whether an example illustrates, verifies, or disproves. Do not write “the general case is similar” after examples unless the general mechanism has already been proved.

## Endings

End a proof with its actual conclusion, not a restatement of the plan. End a paper with consequences or sharply formulated open problems, not a generic summary.

## Presentation review

Read the introduction, section openings, theorem statements, and proof outlines consecutively, temporarily skipping technical details. They should reveal the mathematical problem, the decisive idea, the dependencies, and the route to each main conclusion. Then compare that account against the full proofs: repair missing stages, hidden uses of hypotheses, inaccurate references, and unannounced changes of scope. Remove repeated orientation that adds no new information, while retaining a useful opening for each argument.

## Representative style anchors

These are sources for expository decisions. The practical questions and tests above are adaptations. Cite mathematical sources in the paper where their results enter. Keep these style references in the writing guide unless they themselves are relevant to the argument.

- **Alexander Grothendieck.** In *Récoltes et Semailles*, III, note 122, “La mer qui monte”, see the [French excerpt under that heading](https://paisajes.matcuer.unam.mx/spip.php?article1151=&lang=es) and [original contents, p. 51 of the scan](https://webusers.imj-prg.fr/~leila.schneps/grothendieckcircle/RS0orig.pdf#page=51). Ask which change of setting makes the hard assertion a natural consequence. Explain the exact work done by the new definition and return to the original example.
- **Jean-Pierre Serre.** [*How to write mathematics badly*, Harvard, 2003, transcript, “On Proofs” at 5:15 and “On References and Proofs, again” at 42:18](https://bpb-us-w2.wpmucdn.com/web.sas.upenn.edu/dist/0/713/files/2025/05/How_to_write_mathematics_badly__transcript_.pdf#page=3). Read the title as irony. Define symbols when needed, name the difficult lemma, give references the reader can check and verify that the cited passage actually proves the claim.
- **William P. Thurston.** [*On Proof and Progress in Mathematics*, §§1–3, arXiv:math/9404236v1](https://arxiv.org/pdf/math/9404236v1). Decide what the intended reader should now be able to explain. Give an example and a formal argument that illuminate each other. Make tacit conventions visible when writing across fields.
- **Hülya Argüz, Pierrick Bousseau, Rahul Pandharipande and Dimitri Zvonkine.** [*Gromov–Witten theory of complete intersections via nodal invariants*, J. Topol. 16 (2023), 264–343](https://doi.org/10.1112/topo.12284), introduction, “The algorithm for complete intersections”, Theorem D and (6), starting on p. 272. Read how Theorems A–C enter the reconstruction and how the exceptional cases are separated. The discussion after Theorem D cites [60, Section 0.5.4] in the journal text and [54, §0.5.4] in the [author-hosted text, §0.6](https://people.math.ethz.ch/~rahul/ABPZ.pdf#page=10). This is a reason to check locators in the edition used. [Published text](https://www.research-collection.ethz.ch/server/api/core/bitstreams/c8e0c356-d26b-4ea9-a2b5-4c4a88b08543/content#page=10)
- **Dan Abramovich, Qile Chen, Mark Gross and Bernd Siebert.** [*Punctured Logarithmic Maps*, Memoirs of the European Mathematical Society 15 (2025), §§1.1–1.3, especially Theorems A and B](https://doi.org/10.4171/MEMS/15). Follow the motivation from negative contact orders to the geometric features that change the theory and then to the precise statements. [Published text](https://ems.press/content/book-files/49902?nt=1#page=10)

Both mathematical works are joint papers. These observations concern their texts and make no attribution of particular sentences to individual authors.
