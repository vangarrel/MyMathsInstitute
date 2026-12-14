---
name: discovery-proofs
description: "Run an explicitly requested portfolio of parallel mathematical research routes with durable proof and frontier records."
---

# Discovery proofs

Use this explicitly requested portfolio workflow for durable, parallel mathematical research. For ordinary sustained discovery, prefer `discover-prove-math`. When continuing a native programme, retain its contract, immutable inputs, registries, file format, and evidence gates; do not initialise another controller or rewrite historical acceptance records.

## Mathematical work

The root coordinates the agreed goal, route selection, resources, promotion and final status. Start a new programme with a short interview about the intended discovery, precise success criterion, constraints and decisions the researcher wants to keep. Use the supplied definitions and scope. Clarify unresolved choices one at a time, reflect the answers in the brief and reuse them on resumption. Alternatives remain labelled branches until adopted. Use the smallest record that preserves the programme's exact claims, evidence, failed routes, and frontier.

Follow the [research conversation](references/round-orchestration.md#research-conversation) in the parent chat. Announce actual teams and assignments as they form or change, report each team's work at the agreed intervals and send milestones promptly. Seek feedback before committing to a major change. Preserve the [goal history and confirmation](references/goal-update-protocol.md) when updating the target.

**At the start of each new research task use `labyrinth-exploration`, then `moonshot-math-research`, then `discover-hidden-math-structure`.** After the interview, recover the dependencies and earlier failures, then try genuinely different mechanisms on small cases. Explain a revealing example and test a new prediction. Compare predictions, actual results, failed inferences and the first unresolved step before selecting a sustained route. Use the [portfolio rules](references/round-selection-protocol.md#before-choosing-a-route) for separate families. On resumption, use existing tests and update the comparison.

The recurrent work is `literature <-> discovery <-> conjecture -> proof <-> critique -> synthesis`. Choose actual mechanisms, test precise internal variants, and give workers concrete mathematical tasks with separate write paths. Keep first routes independent, then share typed objects with hypotheses and provenance. Inherit model and reasoning settings; a role or historical name is a routing label, never authority. Add specialists only for useful independent work. The native archived protocol has minimum independence requirements; it does not require every roster role or a fixed large panel.

Include [radical honesty between agents](references/agent-roster.md#radical-honesty-between-agents) in every brief. Preserve independent first attempts. Once exchange is allowed, have the agents question one another directly, answer and check repairs. Retain unresolved dissent.

Register source applicability and exact statements before promotion. Distinguish proof, checked citation, exact finite certificate, experiment, and conjecture. A route that restates the original difficulty is `blocked_equivalent_strength`. A counterexample must meet every hypothesis of the statement it refutes. Assess novelty separately by closest sources, exact claimed difference, and dated search scope.

For every route keep [the exact origins and uses](references/literature-protocol.md) of imported inputs, with version, section, result label and hypothesis checks. Maintain wikis for recurring papers. Link the [dated assessment of each attempt](references/portfolio-protocol.md) to the existing registry. Record failed, promising, neutral and fruitful outcomes separately from scheduling and native status codes. Preserve proposals as untested.

Use the [author and critic checks](references/proof-critique-protocol.md) adapted from [ETH SRI ProofCouncil](https://github.com/eth-sri/proof-council) within the existing review gates. For a TeX article or research note include [Section 0 and auto-formalise the subsequent deductions](references/formal-compute-protocol.md). Treat bounded tasks as components of this work and record any gaps.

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
