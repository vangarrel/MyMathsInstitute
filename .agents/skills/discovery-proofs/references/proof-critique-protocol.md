# Proof Generation and Critique Protocol

## Universal proof-audit order

Use this order for authors, team chairs, critics, repair agents, and the fresh referee:

1. Extract the exact theorem and all hypotheses.
2. Build the claim dependency graph.
3. Locate every external theorem and source-scope dependency.
4. Identify unstated assumptions, quantifier changes, category changes, genericity assumptions, branch choices, denominator restrictions, compactness assumptions, and hidden finiteness conditions.
5. Classify issues as fatal, major repairable, minor, or expository.
6. Try independently to refute each theorem-strength intermediate claim.
7. Test smallest examples, extremal and degenerate cases, singular limits, and alternative models.
8. Check whether only a weaker or conditional theorem is supported.
9. Only then propose a correction or complete proof.

## Evidence vocabulary

- `verified`: complete proof, exact correctly scoped source theorem, or exact certificate.
- `plausible`: substantial evidence but an essential argument is missing.
- `conditional`: verified after adding an explicitly stated condition.
- `unresolved`: no surviving proof or disproof.
- `refuted`: exact counterexample, contradiction, failed formalization of the exact statement, or exact computation.

No essential claim in an accepted proof may be merely plausible or unresolved.

## Independent author cells

For a load-bearing theorem, use two or more isolated teams. Each team should contain:

- a constructive/domain prover;
- a proof architect, example analyst, or computational verifier;
- a chaotic jester or adversarial mechanism challenger;
- a team chair after member work is complete.

Members write unique files. The team chair may read only authoritative inputs and its own members before cross-pollination. Required team artifacts:

```text
proposal.tex
research_notes.tex
claim_ledger.json
source_candidates.json
jester_assessment.tex
team_summary.md
```

## Claim ledger

Each substantial claim records:

```json
{
  "claim_id": "C001",
  "statement": "...",
  "essential": true,
  "assumptions": ["..."],
  "dependencies": ["C000"],
  "support_kind": "proof|source_theorem|formal_certificate|exact_computation",
  "support_location": "proof.tex:line ...",
  "source_ids": [],
  "disproof_attempts": ["..."],
  "checked_by": ["agent-id"],
  "status": "verified",
  "proof_hash": "..."
}
```

A global assertion such as “the constructions are compatible” must itself be a claim with a proof or exact source.

## Source-scope audit

For every load-bearing external theorem, record:

- arXiv or bibliographic ID;
- exact source path and theorem/lemma number;
- verbatim mathematical scope in a bounded paraphrase;
- source hypotheses;
- source conclusion and direction;
- coefficient ring, ambient category, regularity, compactness, characteristic, dimension, or genericity conditions;
- manuscript claim IDs supported;
- explanation of hypothesis matching;
- auditing agent and status.

An umbrella citation or theorem name does not satisfy this requirement.

## Canonical proof freeze

The phase chair writes one canonical proof capsule. Before criticism:

1. ensure it is a standalone TeX document;
2. fill the claim ledger and source-scope map;
3. compile it;
4. compute SHA-256 of the TeX and authoritative source files;
5. write the hash to every critic prompt and report.

Any mathematical edit creates a new hash. Earlier critic acceptance becomes stale.

## Critic teams

Use at least:

- a continuity team that reads prior major findings and checks repairs;
- a fresh team blind to earlier critic discussion;
- relevant domain and foundations specialists;
- a counterexample/boundary hunter;
- formal or exact-computation critics when suitable.

Every finding must contain:

```json
{
  "finding_id": "K001",
  "severity": "fatal|major|minor|expository",
  "location": "proof.tex:lines ...",
  "claim_ids": ["C004"],
  "failed_inference": "...",
  "dependencies": ["C002"],
  "evidence_or_test": "...",
  "repair_requirement": "...",
  "acceptance_test": "...",
  "status": "open|fixed|superseded|false_positive"
}
```

## Severity

- **Fatal:** theorem false, circular, or unproved without a materially new idea.
- **Major repairable:** essential gap with a concrete local repair or hypothesis change.
- **Minor:** non-load-bearing imprecision or local omission that does not threaten the theorem after correction.
- **Expository:** mathematics complete; only readability or organization is affected.

Do not downgrade a missing essential lemma to exposition.

## Consensus and fresh review

Critic consensus is claim-level reconciliation, not a vote. It must retire every serious finding as fixed, still open, superseded, or false positive. A canonical proof receives provisional acceptance only when no fatal or major finding remains.

Then run a fresh referee with no access to team votes, author confidence, or prior social narrative. It receives only:

- authoritative problem and contract;
- canonical proof and bibliography;
- necessary source documents;
- canonical and source hashes.

If it rejects, the result is not accepted. If the proof changes, rerun it.

## Publication-level standard

An accepted proof should be suitable for expert scrutiny without relying on hidden chat context. In particular:

- definitions precede use;
- all maps, spaces, topologies, coefficient systems, and conventions are fixed;
- quantifiers and uniformity are explicit;
- every induction has a well-founded parameter and complete base case;
- every limit or compactness argument states the topology and hypotheses;
- every algebraic operation states domains and invertibility assumptions;
- every analytic estimate tracks constants and parameter dependence when material;
- every geometric gluing or descent step proves compatibility;
- every appeal to literature has exact scope;
- no essential phrase is left as “routine” without proof or precise citation.
