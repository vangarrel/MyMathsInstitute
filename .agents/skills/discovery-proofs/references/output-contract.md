# Output, Validation, and Promotion Contract

## Required user-facing output

The user-facing `output/` directory is cumulative and contains only audited mathematical results plus a compiled index. Research traces remain under `rounds/` and `portfolio/`.

```text
output/
  manifest.json
  references.bib
  round-evaluations.md
  round-evaluations.json
  root-synthesis-inputs.json
  progress-index.tex
  progress-index.pdf
  accepted/
    S0001-short-slug/
      proof.tex
      proof.pdf
      references.bib
      claim_ledger.json
      source_scope.json
      critic_report.tex
      critic_report.pdf
      verdict.json
      provenance.json
  round-syntheses/
    round-001/
      synthesis.tex
      synthesis.pdf
      references.bib
      proof_coverage.json
      provenance.json
  synthesis/
    synthesis.tex
    synthesis.pdf
    proof_coverage.json
    provenance.json
  solution/
    solution.tex
    solution.pdf
    ...
```

`output/solution/` is reserved for a verified proof of the original target. `output/synthesis/` is the root's integrated end-of-programme document and may instead record clear substantial supporting progress with an explicit unresolved frontier.

## Standalone proof capsule

Each `proof.tex` must compile independently and contain:

1. title and stable statement ID;
2. a hash-bound status pointer; final `verified` or `conditional` status is recorded in `verdict.json` and `provenance.json` without changing the audited TeX;
3. exact theorem statement;
4. assumptions and ambient category;
5. definitions and notation needed for self-containment;
6. dependencies on earlier verified statement IDs;
7. complete proof;
8. source-scope notes for load-bearing external theorems;
9. limitations, sharpness, or boundary of the result;
10. bibliography.

In a research note or article, collect every conjecture used as an input in Section 0, or state that none are used. Label the conditional deductions explicitly. Keep unrelated open questions separate from these premises. In an integrated manuscript give one Section 0 for the whole text, preserving the audited payloads and citing their precise dependencies. Plan this before freezing the source. See [formal coverage](formal-compute-protocol.md).

The canonical TeX encloses the complete reusable mathematical payload—from exact statement through definitions, dependencies, proof, checks, source scope, and target relation—between `% DP-AUDITED-PAYLOAD-BEGIN SNNNN` and `% DP-AUDITED-PAYLOAD-END SNNNN`. Freezing records its SHA-256 and byte count. Critics still audit the hash of the entire standalone proof; the payload hash exists to prove exact inclusion in later synthesis documents.

## Critic report

The promoted critic report states:

- canonical proof hash and source hashes;
- critic team composition and independence mode;
- every serious finding and disposition;
- formal/computational coverage;
- consensus verdict;
- fresh-referee verdict;
- residual nonfatal limitations.

## Provenance

`provenance.json` records:

```json
{
  "schema_version": 1,
  "statement_id": "S0001",
  "status": "verified",
  "source_round": 2,
  "canonical_tex_sha256": "...",
  "promoted_tex_sha256": "...",
  "source_hashes": {},
  "consensus_verdict_path": "...",
  "fresh_verdict_path": "...",
  "compiled_pdf_sha256": "...",
  "promoted_at": "ISO-8601"
}
```

The canonical and promoted TeX hashes must match.

## Round gate dispositions

`05-synthesis/decisions.json` uses:

- `solved`: target solution accepted;
- `promote_progress`: one or more supporting statements accepted;
- `continue`: no promotion, but a concrete next round exists;
- `blocked`: no honest continuation within current constraints.

For `solved` and `promote_progress`, `accepted_statement_ids` must be nonempty. For `solved`, `target_solved` is true and `solution_statement_id` identifies a verified target statement. Promotion copies that byte-identical canonical target proof to `output/solution/solution.tex`.

## Successful round synthesis

A round with disposition `solved` or `promote_progress` must also produce `05-synthesis/synthesis_report.tex`. This is a standalone mathematical article, not a project report. It contains:

1. the round remit and its relation to the original and current goals;
2. every promoted theorem with exact hypotheses and statement ID;
3. exactly one byte-identical copy of every accepted proof's complete marker-delimited audited payload;
4. exact dependencies, source-scope notes, and canonical proof hashes;
5. limitations and the remaining frontier;
6. the round orchestrator, synthesis chair, critic verdicts, and provenance.

The strict gate deletes any pre-existing build products, freshly compiles it, rejects unresolved citations or references, verifies the exact registered statements and payload inclusion, and writes `gate/proof_coverage.json`. The root, not the round orchestrator, copies each accepted snapshot into its own `output/round-syntheses/round-NNN/` bundle, freshly compiles the PDF there, and records source/PDF hashes and build provenance. Per-round bundles prevent a later bibliography from changing whether an earlier synthesis compiles. A failed, irrelevant, unproductive, or merely speculative round remains under `rounds/` and is not copied here.

## Root evaluation ledger

Before promotion, the root supplies `decisions.json.root_evaluation` with its reasoned verdict and mathematical analysis. Promotion validates that authorship, then automatically upserts `output/round-evaluations.json`, regenerates `output/round-evaluations.md`, and refreshes `output/root-synthesis-inputs.json`. The ledger records the synthesis and coverage hashes, exact proved statements and evidence states, dependencies, relation to the immutable original problem and current goal, changed frontier, limitations, and a verdict such as decisive, substantial, useful but local, orthogonal, or superseded.

Before writing a final programme synthesis, the root rereads both evaluation ledgers and the original input. Draft under `programme-synthesis/canonical/`, not directly in output. The document integrates every entry in the live root-input manifest, prints every input hash, embeds every accepted proof payload exactly once, and states whether the target is solved, partially advanced, blocked, or unresolved. Freeze it, bind its proof-coverage manifest, claim ledger, and source scope, obtain two-team critic consensus plus a distinct fresh critic, validate, then promote. Any later successful-round promotion changes the root-input set, invalidates a frozen integration and its reviews, and marks a previously promoted synthesis stale until rebuilt. Closing after substantial progress never authorizes `output/solution/`.

## Strict promotion checks

For every accepted statement:

- registry status is `verified` or valid `conditional`;
- exact statement in the proof matches the registered statement or a documented equivalent rendering;
- claim ledger has no essential plausible/unresolved entries;
- source-scope map has no load-bearing unresolved entries;
- consensus and fresh verdicts accept the same hash;
- proof TeX has no placeholder or gap marker;
- proof and critic reports compile;
- every compile starts after removing stem-scoped generated files, leaves the TeX hash unchanged, produces a nonempty PDF, and records its PDF hash;
- any required formal check passes with matching scope;
- promoted TeX is byte-identical to the canonical snapshot.
- every round and programme synthesis has a matching proof-coverage manifest proving inclusion of each exact registered statement and exactly one copy of every complete audited payload;
- the programme synthesis is frozen against the current root-input manifest and evaluation-ledger hashes.

## Cumulative index

`progress-index.tex` should summarize:

- target problem and solution status;
- promoted verified statements with IDs and dependencies;
- which statements form a route toward the target;
- rigorously refuted conjectures or no-go results;
- blocked approach families and exact blockers;
- current frontier.
- successful round syntheses and the integrated root synthesis, when present.

The index is a map, not a substitute for proof capsules.

## Best-known versus accepted

`best/` may contain a clearly labelled best-known unaccepted proof attempt for internal continuation. Never copy it into `output/accepted/` or `output/solution/` until all gates pass.
