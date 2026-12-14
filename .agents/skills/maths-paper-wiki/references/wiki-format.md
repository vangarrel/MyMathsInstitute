# Wiki format and page templates

## Contents

- Output directory
- Page content
- Stable identities and source evidence
- Manifest schema
- Minimal illustrative records
- Mechanical checks and delivery

## Output directory

Use this minimal navigation structure. Add focused directories only when needed; group routine items instead of creating an empty page per sentence.

```text
paper-wiki/
  index.md
  notation.md
  assumptions.md
  reading-map.md
  proof-map.md
  sources.md
  questions.md
  review.md
  wiki.json
  results/          # Definitions, constructions, statements; may be grouped
  proofs/           # Detailed proof routes when too long for a result page
  examples/         # Optional running example and nonexamples
  assets/           # Only figures or other assets actually referenced
```

Default to standard Markdown links and LaTeX math. Use explicit HTML anchors such as `<a id="thm-main"></a>` for stable fragments, especially on grouped pages. Include a link to `index.md` on each page. Give results and proof pages links to prerequisites, their uses, and the appropriate next reading step. Use relative links for a portable directory. Translate these links to the destination's native links if saving individual native pages.

Keep metadata out of the reader's main exposition. Put exact locators and short status notes next to the relevant claims; put detailed inventories and review records on their dedicated pages.

## Page content

### Opening page

State the paper title, authors, version, source, audience, and covered scope. Explain the problem, main result, key idea, and hardest transition. Link the three reading routes. State material limitations briefly and link their details.

### Result or construction page

Use these fields as a guide; omit an empty section rather than filling it with boilerplate:

1. **Identity and source:** stable ID, source label/number and exact location.
2. **Statement:** precise assertion or definition; retain quantifiers and conventions.
3. **Assumptions:** local and inherited assumptions, with their scope.
4. **Meaning:** mathematical interpretation and a useful example.
5. **Role:** obstacle removed and later result using it.
6. **Proof idea:** a short conceptual explanation.
7. **Proof outline:** meaningful steps linked to detailed arguments and dependencies.
8. **Details:** explain the non-obvious transitions; identify assistant reconstructions.
9. **Applications and limits:** justified specialization or unresolved obligation.
10. **Navigation:** prerequisites, uses, proof map, and overview.

### Assumptions and notation

For an assumption, record its source, exact content, scope, results to which it applies, and where the recorded proof uses it. Do not infer necessity from use. For notation, record the object, ambient category/base, local scope, and source. Keep distinct local meanings of the same symbol separate.

### Proof map

Describe the main proof in prose before the graph. Show a compact overview and allow local expansion through links. In each explanation identify the proof route, inputs needed together, hypotheses, intermediate conclusion, justification, and source. Distinguish a recorded invocation from a proposed replacement. A relationship needed merely to state a result belongs in the reading map, not as an inference.

### Sources, questions, and review

List exact accessible sources and versions; register unavailable references honestly. Record source-reading coverage by section or other useful locator. Link open questions to affected claims, with evidence and next mathematical action. Record review scope and reviewer type (assistant, independent agent, human, formal checker), distinguishing source comparison, argument review, and actual formal checking. Give a formal-check claim only with its statement, tool/version, checked dependencies and actual evidence.

## Stable identities and source evidence

Use lowercase alphanumeric segments joined by hyphens, e.g. `thm-comparison`, `assump-proper`, `step-comparison-2`, `src-main`. Do not make theorem numbering the sole identity; preserve IDs across revisions. Display the paper's current number in the title or locator.

Use exact mathematical locators such as `Theorem A; label thm:main`, `Section 3, standing assumptions`, or `Proof of Proposition 4.2, paragraph beginning ...`. Include page numbers when useful. A paper URL alone does not locate a result. Never invent a locator in an unavailable text; identify the citation in the main paper instead and explain what has not been read.

Use the [source record](source-records.md) on the sources page. Give the project uses of recurring results beside their proof steps, with links back to the relevant file and label. For an update, record version changes and affected claims on the review page. Retain the existing manifest schema.

Use short faithful quotations and precise paraphrases with links. Keep assistant explanations distinguishable from source claims. Record a source hash when convenient in the source page, but do not mistake a hash or an agent review flag for a check of mathematical meaning.

## Manifest schema

Write `wiki.json` as a small machine-readable index. Keep the mathematics on the linked pages; avoid duplicating entire proofs in JSON. Use `schema_version: 1`, nonempty `title`, and `scope` with nonempty string fields `requested` and `covered`. Include all six arrays below, using an empty array where appropriate. Do not invent records solely to fill an array.

| Array | Record fields |
| --- | --- |
| `sources` | `id`, `label`, `version`, `location`, `access` |
| `entries` | `id`, `kind`, `title`, `page`, `origin`, `sources`, `assumptions`, `review` |
| `proof_steps` | `id`, `target`, `route`, `page`, `requires`, `assumptions`, `conclusion`, `reason`, `basis`, `sources`, `review` |
| `reading_links` | `from`, `to`, `relation`, `reason` |
| `coverage` | `source`, `locator`, `status`, `notes` |
| `questions` | `id`, `page`, `affects`, `status`, `description` |

Treat optional extra metadata as supplementary and do not rely on the checker to validate it.

Use the following values and rules:

- Source `access`: `read`, `partial`, `unavailable`. Use a descriptive version such as `arXiv v2, 2026-10-01` or `version unspecified, accessed 2026-11-07`; do not invent one. A `location` can be a canonical URL, durable file reference, or retained source path.
- Entry `kind`: `definition`, `assumption`, `construction`, `lemma`, `proposition`, `theorem`, `corollary`, `claim`, `example`, `counterexample`, `remark`, `conjecture`, `external`.
- Entry `origin`: `paper`, `background`, `assistant`, `alternative`. Supply sources for paper/background records; assistant/alternative records may have no source when they are new arguments, but explain their status on the page.
- Review status: `unreviewed`, `source-checked`, `argument-reviewed`, `needs-attention`. These are recorded review states, not correctness certificates. Describe reviewer and scope in `review.md`.
- Each citation in `sources` on an entry or step is `{ "id": "src-main", "locator": "precise passage" }`, referencing a registered source. Distinguish this citation array from the top-level source register.
- Every `page` is a path inside the wiki, optionally with an explicit `#anchor`. Share pages when useful. Keep paths readable and portable.
- Entry and proof-step IDs share a unique namespace. Step `target` is an entry ID. `route` identifies a particular proof, e.g. `source` or `alternative-geometric`; keep alternative routes distinct.
- Step `requires` lists inputs needed **jointly**: entry IDs or other step IDs for the same target and route. Refer to another result through its entry rather than splicing in a step from another proof. Put assumptions in the separate `assumptions` list, which must refer to entries of kind `assumption`.
- Step `basis`: `explicit`, `reconstructed`, `external`, `proposed`. Supply exact citations for explicit/external steps. For reconstructed steps, locate the passage being expanded in the prose and explain the new justification. If an external original is unavailable, cite the passage invoking it and disclose the limitation rather than fabricating a citation into the original.
- Reading `relation`: `explains`, `motivates`, `example-of`, `needed-to-state`. Both endpoints are entry IDs. Document direction; `from` supplies the explanatory material or prerequisite for `to`.
- Coverage `status`: `read`, `partial`, `unread`. Record an exact `locator`, registered `source`, and string `notes` (may be empty). Do not hide an unread section inside a broad claim of full coverage.
- Question `status`: `open`, `resolved`; `affects` lists entry or step IDs. Explain the issue and any resolution in the linked page. Open questions are legitimate outputs, not automatic proof failures.

## Minimal illustrative records

These are schema examples, not evidence about any real paper. Replace all identifiers and locators with those actually observed.

```json
{
  "id": "step-comparison-2",
  "target": "thm-comparison",
  "route": "source",
  "page": "proofs/comparison.md#step-comparison-2",
  "requires": ["lem-local", "step-comparison-1"],
  "assumptions": ["assump-proper"],
  "conclusion": "The locally constructed objects agree on overlaps.",
  "reason": "Apply the compatibility lemma to the two restrictions, after checking its hypotheses.",
  "basis": "explicit",
  "sources": [{"id": "src-main", "locator": "Proof of the comparison theorem, second paragraph"}],
  "review": "unreviewed"
}
```

Create corresponding entry and assumption records; the checker will reject dangling identifiers. Document the actual substitutions and hypothesis checks on the proof page. Do not replace them with the generic reason in this example.

## Mechanical checks and delivery

Run `scripts/check_wiki.py WIKI_DIR` (optionally `--json`) with Python 3.9 or newer. It checks the declared schema, supported local links and anchors, IDs, citation references, and route consistency. It is a bounded Markdown checker, not a complete CommonMark parser; explicit HTML anchors are the most predictable. It skips external URLs and warns when attachment fragments cannot be inspected. It reports apparent step cycles as warnings, because the graph's granularity and induction structure need mathematical interpretation. It does not check truth, necessity, logical completeness, source fidelity, reading coverage, or a claim that a reviewer read a page.

Correct structural errors before delivery. Resolve warnings by completing the work or explaining a real limitation; do not silence them by fabricating sources or review states. Keep deliverables navigable in the actual destination. If a hosted renderer lacks Mermaid, retain the prose outline and dependency table. Save all members of the wiki, not just its opening page.
