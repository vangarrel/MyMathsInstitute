# Claims, evidence, and review

## Claim record

Use stable IDs with explicit revisions. A practical record contains:

```json
{
  "id": "C001",
  "revision": 1,
  "statement": "Exact mathematical statement, including quantifiers",
  "assumptions": [],
  "scope": "Specify parameter range and excluded loci",
  "relation_to_target": "target|supporting|conditional_variant|special_case",
  "dependencies": [],
  "status": "candidate",
  "evidence": [],
  "open_objections": [],
  "formal_coverage": "not_attempted"
}
```

Keep status and scope distinct:

- `candidate` or `plausible`: proposed, with no accepted full proof.
- `verified`: exact claim has a complete audited argument under its stated assumptions.
- `conditional`: deduction is established after a named extra assumption; include that condition in the displayed statement. It does not settle an unconditional target.
- `unresolved`: proof/disproof remains open in this programme.
- `refuted`: a checked counterexample or contradiction disproves this exact statement.
- `blocked`: a specific missing input prevents further work on a route or check.
- `undefined`: definitions or interpretations are insufficient to give a determinate claim.
- `superseded`: retained historical version with a pointer to its replacement.

Compilation failures, absent libraries, and timeouts are formal-task failures, not refutations. A failed proof attempt is not a proof that the theorem is false.

## Source and evidence mapping

Use the [source record and examples](../../maths-paper-wiki/references/source-records.md). Link each use to a TeX label and statement revision. Keep the exact journal, arXiv version, textbook edition or Stacks tag and clause in the record. Check recurring papers against their wikis and update affected uses.

For each dependency record its statement, hypotheses, direction, category/field, conclusion used, proof or primary source location, and who checked the specialization. Preserve bibliographic versions and hash local source bytes. A cited theorem with unchecked hypotheses remains provisional.

For computations record exact input, parameter domain, arithmetic/error model, command/environment, output, independent replay method, and the claim it can logically certify. Exhaustive finite enumeration requires a proof that the enumerated domain is complete. Numerical agreement and independently repeated samples do not establish an unbounded assertion.

## Freeze a review bundle

Create a manifest of the candidate proof, definitions/macros, bibliography, authoritative local sources, computational certificates, Lean maps, and relevant environment/lock files. Hash the manifest's bytes after it lists the individual file hashes. Review reports identify that bundle hash, reviewed claim IDs, reviewer remit, and actual findings.

Retain review versions. A proof or input change invalidates acceptance of the old bundle for the changed result. Reuse an unchanged lemma only by referencing its frozen accepted artifact and checking its interface in the new proof; do not simply replace hashes in old reports. Final integrated output receives a fresh review of its own bundle.

## Critic record

Use the [ProofCouncil adaptation](author-critic.md) for drafting, continuity, fresh reading and the disposition of objections. Distinguish self-review from independent review.

Each serious finding contains: claim and location; exact inference being challenged; severity; mathematical evidence or failed hypothesis; effect on downstream claims; proposed repair; acceptance test; disposition (`open`, `fixed`, `superseded`, or `not_sustained`) with evidence.

Critics check the target independently before reading repair suggestions. Fresh final critics do not receive prior votes, consensus summaries, or favorable rankings. One valid fatal finding prevents acceptance until resolved; counts of accepting reviewers never override a mathematical objection.

## Delivery audit

For a research article or note check [Section 0 and the formal dependencies](../../formalize-lean-proof/references/section-zero.md). Trace the complete argument from each main result back to its hypotheses, inputs and sources. A standard proof may be sketched with a checked precise citation. Supply every new argument and application in full.

An accepted TeX synthesis contains full theorem statements and actual proofs. Audit its logical integration separately from individual lemma acceptance. Freeze the final source bundle, rebuild the PDF from those bytes, inspect references/citations and requested layout, then record source/PDF provenance. If the artifact cannot build, report that limitation without changing mathematical truth status; keep formal publication/promotion status pending if compilation is required.

The root's final status answers the original contract. Supporting results, conditional results, formalized ingredients, and unresolved bridges are explicitly listed, even when all completed subprojects passed their local gates.

## Novelty assessment

Track originality separately from truth and review status. For a claimed contribution, record the search date, source/search scope, closest prior statements and methods, their exact hypotheses, the proposed difference, and links or identifiers. Distinguish `known_result`, `new_proof_of_known_result`, `proposed_new_result`, and `novelty_unverified`. A proof establishes only its stated theorem; search silence does not establish priority. Reassess novelty when the statement, mechanism, or source comparison changes.
