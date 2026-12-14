# Root and Round Orchestration

## Control hierarchy

The parent Codex thread is the root. Run it with the highest model capability and reasoning effort available in the execution environment. Give it a field-matched working name after a major mathematician; the name is a routing tribute and carries no authority. Record the chosen name, field match, model, and reasoning effort in the problem state or contract. If the already-running root cannot change model, state the limitation honestly and use the strongest available configuration rather than pretending it changed.

The root owns:

- the immutable original problem input and success criterion;
- the current versioned mathematical goal;
- the global approach and statement portfolios;
- active-round allocation, supervision, and termination;
- cross-round synthesis, cumulative output, and final closure.

Every round has one dedicated named specialist orchestrator. A round orchestrator may spawn bounded phase teams, serialize its canonical writes, and decide its internal phase transitions. It coordinates frequently with the root but may not silently change the global goal, promote its own work, or close the programme.

## Research conversation

The root speaks with the researcher. At the opening interview, restate what they want to understand and what would settle it. Use a distinguishing example if two interpretations fit. Clarify any important uncertainty before committing to a route. Use a complete brief immediately and invite corrections. On resume, recover the latest decision and verify which assignments are still live.

- [Use the three opening skills](round-selection-protocol.md#before-choosing-a-route) to compare different mechanisms before a sustained proof. Share the strongest objection and what each test changed. Follow the [agent communication instructions](agent-roster.md#radical-honesty-between-agents). Once a team actually starts or changes, name its lead, mathematical question, current test, promised evidence and next report in the parent chat. Explain closures and reassignments.
- Each orchestrator sends the root a short account of each team's work, evidence, obstacle and next test at agreed intervals and round end. Relay this to the user. Say when a report is pending. Announce a milestone or setback immediately with a witness, its exact scope and its effect on the original problem.
- Ask for feedback before an undecided change of target, assumptions, main route or substantial allocation. Give options, tradeoffs and a recommendation. Ask a direct question and continue only work independent of the answer. Silence leaves the choice open. Record the reply, notify affected teams and check late reports against the current goal. Use the [goal update protocol](goal-update-protocol.md) for changes to the mathematical goal.

## Goal refinement protocol

The goal is always the solution of a mathematical problem, not a project-management activity. It may begin functionally, for example “classify the objects exhibiting property P,” but should become progressively more concise and exact as the ambient category, definitions, quantifiers, and plausible theorem boundary stabilize.

The [goal update protocol](goal-update-protocol.md) gives the command for recording a revision and its relation to the original problem. Preserve the following for each revision.

1. the original user formulation and its hash;
2. the previous goal version;
3. the proposed precise mathematical statement;
4. definitions, hypotheses, ambient category, and quantifiers;
5. the logical relation to the original problem: exact solution, sufficient route, necessary subproblem, meaningful special case, obstruction, or adjacent result;
6. an alignment argument explaining why the change solves or advances the original problem;
7. unresolved interpretation choices and whether user confirmation is needed.

The root must reread the original input before adopting a materially changed exact target. Ask the user to confirm when two reasonable formulations would change the theorem, admissible assumptions, or meaning of success. Do not ask when standard conventions settle the issue without changing substance.

## Concurrent round portfolio

Rounds are independent one-mechanism programmes and may overlap in time. The root launches them only through the reviewed proposal gate, when their primary mechanisms are genuinely diverse and sufficient capacity remains for source auditors, fresh critics, and synthesis. Each round manifest records:

- dedicated orchestrator and field match;
- selected proposal hash, current goal hash, one primary family, internal variants, and target link;
- initial phase-team plan;
- adaptive time/token budget or qualitative resource envelope;
- grace opportunity, mathematical milestones, kill criteria, and event-triggered review checkpoints;
- unique team write paths and independence boundaries;
- active, promising, blocked, irrelevant, unproductive, successful, or closed status;
- closure reason and salvageable artifacts.

The root reviews rounds at mathematical events. Continue or enlarge a round when it produces exact target-relevant statements, new mechanisms, verified source matches, counterexamples, proof advances, or repairable critic findings. After the grace opportunity, close a round when its mathematics is irrelevant, duplicates a dominated route, repeatedly restates an equivalent-strength blocker, or loops without new falsification evidence. Preserve artifacts and the exact closure reason.

After the root verifies the orchestrator's diagnosis and the grace period, record non-successful closure deterministically:

```bash
python <skill-dir>/scripts/close_round.py \
  --round-dir <round-dir> --status <irrelevant|unproductive|blocked|superseded> \
  --reason "<concrete mathematical diagnosis>" \
  --salvage-note "<retained statements, examples, sources, or exact blocker>" \
  --closed-by <root-working-name> --grace-period-observed \
  --checkpoint-review <registered-review.json>
```

`close_round.py` freezes `context/round-handoffs/round-NNN/handoff.{json,md}` together with round and global-state snapshots, then returns `review_checkpoint`. The root rereads the handoff, live state, and current goal, verifies the immutable hashes, and acknowledges checkpoint review. This works without host compaction:

```bash
python <skill-dir>/scripts/round_compaction.py acknowledge \
  --round-dir <round-dir> --acknowledged-by <root-working-name> \
  --checkpoint-reviewed
```

This acknowledgement attests checkpoint rereading; it does not claim a host compaction event. See [checkpoint protocol](checkpoint-protocol.md) for optional real-event attestation and legacy-state support. `start_round.py` and all programme-synthesis entry points refuse to proceed while an acknowledgement is pending. Successful promotion creates the same handoff automatically, so the transition applies to every round outcome. If a non-successful round has already produced `synthesis_report.tex`, `close_round.py` freshly compiles it and refuses closure on any compilation or unresolved-reference failure; early-terminated rounds need not invent a synthesis.

## Round orchestrator duties

The orchestrator manages the phase graph

```text
literature <-> discovery <-> conjecture -> proof <-> critique -> synthesis
```

and is responsible for forward motion within reasonable time. It:

- coordinates with the root on remit, goal alignment, resources, and closure;
- selects diverse, relevant agents for every phase;
- uses mostly explorers and source auditors in literature;
- mixes domain experts, possibility explorers, ideation agents, example miners, counterexample hunters, and chaotic jesters in discovery;
- uses rigorous domain mathematicians and statement specialists to turn discovery output into exact conjectures;
- uses mainly relevant expert mathematicians for load-bearing proofs;
- uses precise expert critics, source auditors, foundations auditors, and counterexample hunters in critique;
- keeps teams independent long enough to expose genuinely different routes, then schedules recorded cross-pollination;
- defines unique artifact paths and explicit handoff packets between phases;
- launches new attempts or repairs when critique identifies a concrete mechanism;
- closes the round when it is irrelevant or unproductive, exactly blocked, or successfully synthesized.

Round artifacts move through immutable handoff packets. Literature gives source statements and definitions to discovery and conjecture; discovery gives constructions, examples, and candidate mechanisms to conjecture; conjecture gives exact registered statements and proof/disproof tests to proof; proof gives frozen hashes and claim ledgers to critique; critique returns hash-bound findings to proof repairs; synthesis receives only audited artifacts. Preserve dissent and provenance during every transfer.

## Successful rounds and programme closure

A promising round is successful only when `05-synthesis/synthesis_report.tex` is standalone, states the exact results, embeds exactly one byte-identical marker-delimited payload for every complete audited proof, identifies dependencies and target relevance, freshly compiles without unresolved references, and passes `proof_coverage.json`. The round orchestrator then asks the root to evaluate it. The root writes `decisions.json.root_evaluation`; promotion verifies the gates, copies the synthesis and coverage manifest to `output/round-syntheses/`, upserts the structured evaluation ledger, regenerates its Markdown view, and refreshes the root-input manifest with:

- round and synthesis path/hash;
- exact proved statements and evidence states;
- dependency relation to the current and original goals;
- what obstacle was removed or what frontier changed;
- limitations, blockers, and whether another round should use the result;
- root verdict: decisive, substantial, useful but local, orthogonal, or superseded, with mathematical reasons rather than a numerical score.

When accepted round syntheses amount to clear and substantial progress, the root creates a separately frozen programme synthesis under `programme-synthesis/`. It must cover the current root-input manifest and embed all accepted proof payloads exactly. Two critic teams and a distinct fresh critic audit its exact hash, proof coverage, claim ledger, input hashes, source scope, and target-status honesty. Any later successful promotion invalidates that freeze and its reviews. Only `promote_programme_synthesis.py` writes current material to `output/synthesis/` and closes the operational goal. Put material in `output/solution/` only if a verified target proof separately passes its solution gates.
