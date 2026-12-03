---
name: discovery-proofs
description: "Run an explicitly requested portfolio of parallel mathematical research routes with durable proof and frontier records."
---

# Discovery proofs

Use this explicitly requested portfolio workflow for durable, parallel mathematical research. For ordinary sustained discovery, prefer `discover-prove-math`. When continuing a native programme, retain its contract, immutable inputs, registries, file format, and evidence gates; do not initialise another controller or rewrite historical acceptance records.

## Mathematical work

The root owns the exact goal, route selection, resource limits, promotion, and final status. Infer definitions and scope from the request and sources; ask only about choices that materially change the mathematics. Alternatives remain labelled branches until adopted. Use the smallest record that preserves the programme's exact claims, evidence, failed routes, and frontier.

The recurrent work is `literature <-> discovery <-> conjecture -> proof <-> critique -> synthesis`. Choose actual mechanisms, test precise internal variants, and give workers concrete mathematical tasks with separate write paths. Keep first routes independent, then share typed objects with hypotheses and provenance. Inherit model and reasoning settings; a role or historical name is a routing label, never authority. Add specialists only for useful independent work. The native archived protocol has minimum independence requirements; it does not require every roster role or a fixed large panel.

Register source applicability and exact statements before promotion. Distinguish proof, checked citation, exact finite certificate, experiment, and conjecture. A route that restates the original difficulty is `blocked_equivalent_strength`. A counterexample must meet every hypothesis of the statement it refutes. Assess novelty separately by closest sources, exact claimed difference, and dated search scope.

## Native programme resources

Read only the resource needed for the current phase:

- [Setup](references/setup.md) and [architecture](references/architecture.md): creating or understanding the recorded workspace.
- [Portfolio](references/portfolio-protocol.md), [round selection](references/round-selection-protocol.md), and [orchestration](references/round-orchestration.md): `approach_registry.json`, `round_proposals.json`, distinct mechanisms, event-based allocation, and closure.
- [Literature](references/literature-protocol.md): primary-source checks and `literature/arxiv/` source provenance.
- [Discovery](references/discovery-protocol.md) and [statement contracts](references/statement-contract.md): `statement_registry.json`, conjecture triage, and precise target relations.
- [Proof and critique](references/proof-critique-protocol.md): immutable proof capsules, source hypotheses, ordinary and fresh independent criticism.
- [Formal and compute](references/formal-compute-protocol.md): exact evidence binding; use `formalize-lean-proof` for bounded Lean construction without another controller.
- [Output contract](references/output-contract.md) and [programme synthesis](references/programme-synthesis-protocol.md): `proof_coverage.json`, `root-synthesis-inputs.json`, exact audited proof inclusion, and integration checks.
- [Checkpoint protocol](references/checkpoint-protocol.md): hash-bound handoffs and truthful rereading, with host compaction optional.
- [Agent roster](references/agent-roster.md): optional role templates when configuring workers.

## Acceptance and continuation

Repair objections and recheck affected dependencies against the new snapshot. Preserve valid dissent. Native proof promotion requires independent author work, continuity and independent criticism, and a separate fresh critic bound to the final proof/source hash. Source, formal-alignment, compile, and coverage gates remain mandatory for the claims they govern. A script pass or agreement is not mathematical proof. If required review is unavailable, preserve and deliver the candidate with its limitations; do not invent approval.

Run `scripts/validate_round.py` before `scripts/promote_outputs.py`. `promote_negative_progress` accepts only verified obstructions or counterexamples. A successful round is not programme completion: integration uses `scripts/validate_programme_synthesis.py` and its promotion gate. Keep exact theorem status distinct from the closure of a research session.

At meaningful round handoffs, save and reread the checkpoint, reconcile live state and the current goal, and acknowledge with `scripts/round_compaction.py acknowledge --checkpoint-reviewed` using the required round and root arguments. This works in the current context without `/compact`. Invoke compaction only through a supported host operation and attest it only if it actually occurred. Existing historical records remain intact.

Continue while a new mechanism, test, or repair is available within the user's constraints. Otherwise preserve the strongest justified mathematics and the exact unresolved frontier. Deliver actual proofs or counterexamples, conditional hypotheses, novelty limits, review provenance, and precise Lean coverage, with standalone requested artifacts.
