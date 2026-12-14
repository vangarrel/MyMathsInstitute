# From a source to a proof

Keep one record for the work and one short entry for each use. Use the existing bibliography, proof map, lab book or source register. For a single answer the citation and explanation in the answer can do both jobs. Preserve original files. When working read-only, return the corrections and where they belong.

## Identify the input

- For a paper give the authors, title, version actually read, journal, year, pages and DOI when available. Prefer the checked journal text, including corrections. A versioned arXiv preprint is a good source in its own right. If that is the text read, cite its identifier with `vN` and its numbering. Record a related publication separately. Never transfer the labels or claim equivalence between versions without comparing the passages.
- A textbook may be the clearest source. Record author, title, edition, chapter, section and result. For the Stacks Project give the permanent tag, exact item and clause, and date checked or source revision. Record changes in a living reference. Prefer a theorem or equation label with its section. For an unnumbered argument give the section, printed page and a recognisable paragraph or display. Distinguish PDF indices from printed pages.
- For a local manuscript, idea, objection, diagram, computation, dataset or code dependency, record the actual contributor or origin where known, date or revision, path or stable identifier, precise passage, region, cell or declaration, and what was adapted. Connect generated data to its inputs, command, environment and output. Credit a suggestion separately from its proof. Mark unknown provenance as unknown. Keep private paths and correspondence in the working record.
- For a method incorporated into a skill, cite the relevant primary passage or pinned implementation next to the adaptation. Say which choices are local. Recheck it when the method changes.

## Check the use

Give a stable key to the source and link each use in both directions. A compact row can hold the following.

| Where used | Checked source | What follows | What remains |
| --- | --- | --- | --- |
| Claim, TeX label, proof step or output | Key, version, § and result or equation, date checked | Exact clause and direction, substitutions, hypotheses discharged here or by named lemmas | Local deduction, discrepancy, missing condition or unchecked passage, affected claims |

Read standing assumptions, definitions and relevant corrections. Compare objects, maps, signs, base, coefficients, completion and quantifiers. If a citation covers only part of the step, prove the difference or name the gap. Track a lead, a verified statement and a verified application separately. An inaccessible citation cannot settle a claim. Preserve the author's own status when reporting what a paper says. Do not turn an access problem into a conjecture.

Cite the result **at the inference** as well as in the bibliography. On revision follow the use links back from each changed input, retain prior versions, check the new numbering and hypotheses, and update proofs, dependent claims, bibliography, wiki and formal evidence together. A changed application needs renewed checking even with the same citation key.

## Two applications

**Localisation.** In a commutative ring let $S$ be multiplicative and $M$ a module. In [Stacks Project, Tag 00CM, §10.9, relation preceding Definition 10.9.6](https://stacks.math.columbia.edu/tag/00CM) (checked 12 December 2026), take the two denominators to be $1$ and the second numerator to be $0$. Thus $x/1=0$ precisely when some $s\in S$ kills $x$. Injectivity still requires that every such element $x$ vanish. Use a local citation such as `\cite[Tag 00CM, \S10.9, before Definition 10.9.6]{Stacks}` and give the substitution. The [worked proof](../../formalize-lean-proof/examples/localisation/Recovery.tex) uses exactly this distinction.

**Mirror symmetry.** [Van Garrel and Siebert, arXiv:2610.04252v1, §1, (1.1) and Theorem A](https://arxiv.org/html/2610.04252v1#S1) (checked 12 December 2026) concern the stated local plane geometry and $d>0$. Record separately the signed combination of logarithmic coefficients, the degree bound $2d-2$ and the value $dN_d$ at zero. Interpolation uses the bound. Identification of that value with a closed invariant uses the geometric theorem. Neither transfers to a different degeneration merely by changing the variable name. See the [worked test](../../moonshot-math-research/references/wall-coefficients.md).

## Maintain the paper wiki

For a paper used repeatedly or foundational to several arguments, find the canonical wiki by title, DOI or arXiv ID. Check its revision against the source. Within project maintenance, create a concise entry if absent, and extend it at substantive use, correction, version change and handover. Link the question, definitions, main construction, exact passages, assumptions, proof steps, example, known limits, open questions and project uses. Record coverage and date. A focused entry can cover one result. Label its scope, preserve prior IDs and reader edits, and use [the full wiki workflow](../SKILL.md) for a whole-paper companion. Reopen affected pages and dependent claims after a change. A wiki helps the next reader find and understand the source. Check the source itself before relying on it.
