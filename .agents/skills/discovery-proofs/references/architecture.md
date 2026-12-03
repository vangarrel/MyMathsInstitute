# Architecture

## Purpose

`discovery-proofs` combines a goal-refining research portfolio with strict author–critic proof councils. The parent task is the root controller; distinct mathematical rounds may run concurrently under dedicated coordinators when useful. Workers inherit configured settings. The filesystem is durable state, and deterministic scripts are the artifact gate. Mathematical authority comes from proofs, source audits, counterexamples, and exact certificates—not from names, agent count, or model confidence.

The [design history](design-lineage.md) explains which parts came from the experimental loop and proof council, and why the portfolio keeps a separate registry of mathematical statements.

## Root and six-phase round state machines

The root state is global:

```text
ORIGINAL_PROBLEM_FROZEN
   |
   v
FUNCTIONAL_GOAL -> PRECISE_GOAL_V1 -> ... -> PRECISE_GOAL_VN
   |                    |
   |                    \----> USER_CONFIRMATION when meaning or success changes
   v
CONCURRENT_ROUND_PORTFOLIO
   |       |       |
 round A round B round C ...
   |       |       |
   \-------+-------/
           v
ROOT_EVALUATION -> LIVE_ROOT_INPUT_MANIFEST -> FROZEN_PROGRAMME_SYNTHESIS -> INDEPENDENT_PROGRAMME_GATE -> PROGRAMME_CLOSED
                         ^                         |
                         |                         \----> INVALIDATED_BY_LATER_SUCCESSFUL_ROUND
                         |
                         \----> VERIFIED_TARGET -> SOLUTION_PROMOTED
```

Each dedicated round orchestrator runs:

```text
INITIALIZED
   |
   v
PROPOSAL_RELEVANCE_REVIEW + PROPOSAL_NOVELTY_REVIEW
   |
   v
ROUND_CREATED_FOR_ONE_PRIMARY_MECHANISM
   |
   v
LITERATURE_BASELINE
   |       ^
   v       |
DISCOVERY_FREE_EXPLORATION
   |
   v
MECHANISM_EXTRACTION
   |
   v
STATEMENT_CRYSTALLIZATION
   |
   v
CONJECTURE_TRIAGE
   |       \
   |        \----> REFUTED / RETIRED / BLOCKED
   v
PROOF_INDEPENDENT
   |
   v
PROOF_CROSS_POLLINATION
   |
   v
CANONICAL_PROOF_FROZEN
   |
   v
CRITIC_INDEPENDENT + SOURCE / FORMAL / COMPUTE CHECKS
   |
   v
CRITIC_CONSENSUS
   |      |       \
   |      |        \----> REJECT -> PORTFOLIO UPDATE
   |      v
   |    REVISE -> PROOF OR CONJECTURE PHASE
   v
FRESH_CRITIC
   |      \
   |       \----> REJECT -> NEW ROUND
   v
SYNTHESIS
   |        |          |          \
   |        |          |           \----> BLOCKED
   |        |          \----> CONTINUE
   |        \----> PROMOTE_PROGRESS / PROMOTE_NEGATIVE_PROGRESS
   \----> SOLVED
   |
   v
DURABLE_HANDOFF -> HASH_VERIFICATION_AND_REREAD -> CHECKPOINT_ACK
```

The recursion target is evidence-dependent. A critique may send work back to proof repair, statement reformulation, or entirely new discovery. A verified theorem may create new downstream statements. A blocked theorem-strength gap redirects capacity to other approach families.

## Control plane

The root uses its configured model and reasoning level. A field-matched name is an optional routing label. It:

- freezes the original problem and owns the problem contract and success criterion;
- owns and versions the current goal, progressively sharpening it from a functional formulation to an exact mathematical statement;
- checks every goal revision against the original input and asks for user confirmation when the revision could change the theorem or meaning of success;
- selects independently reviewed, goal-hash-bound round proposals and phase boundaries;
- appoints a dedicated named specialist orchestrator, one primary mechanism, internal variants, resource envelope, milestones, kill criteria, grace opportunity, and event-triggered checkpoints for each round;
- may keep several mathematically diverse rounds active at once;
- continues promising rounds and closes irrelevant, dominated, or looping rounds after their grace period;
- defines blind team assignments;
- protects independence and portfolio diversity;
- chooses model tiers and relevant named deep agents;
- decides when cross-pollination is allowed;
- serializes canonical writes and registry updates;
- launches source, formal, and compute checks;
- asks only genuinely user-dependent questions;
- invokes validators and promotion;
- supplies a gate-checked evaluation for every successful round; promotion maintains `output/round-evaluations.json/.md` and `output/root-synthesis-inputs.json`;
- writes the integrated root synthesis when the portfolio makes clear substantial progress;
- decides whether a new round has a materially new mechanism and when to close all agent work and the operational goal.

No subagent may promote a theorem. Phase chairs may write canonical phase artifacts only to their assigned paths.

## Round control plane

Every round has one dedicated named specialist orchestrator, distinct from the root control role. It coordinates frequently with the root and is responsible for forward motion, team selection, phase handoffs, independence windows, cross-pollination, repairs, and timely closure. It manages the recurrent graph

```text
literature <-> discovery <-> conjecture -> proof <-> critique -> synthesis.
```

Literature uses mostly explorers and source auditors. Discovery deliberately mixes domain experts, broad explorers, ideation roles, example/counterexample workers, and a chaotic jester. Conjecture uses rigorous mathematicians who normalize ideas into exact statements. Proof uses primarily domain experts. Critique uses precise high-detail expert critics and independent source, logic, boundary-case, and formal auditors. Synthesis is serialized under a named chair and the round orchestrator.

The round closes in one of three honest ways: irrelevant or unproductive after the grace period; exactly blocked with a theorem-strength frontier and salvage record; or successful with a standalone synthesis containing precise results and rigorous complete audited proofs. Closure then freezes a hash-bound context handoff. The root verifies and rereads that handoff and acknowledges checkpoint review before another launch or programme synthesis; host compaction is optional. Only the root may copy a successful synthesis into cumulative output.

## Data plane

The problem directory stores four kinds of state:

1. **Authority:** problem, contract, user material, notation, and source files.
2. **Portfolio:** approach families, reviewed round proposals, statements, dependencies, typed cross-pollination packets, blockers, and frontier.
3. **Round evidence:** independent work, synthesis, canonical proofs, criticism, formal checks, computation, and gates.
4. **Promoted output:** immutable standalone proof documents, exact proof-coverage manifests, successful round syntheses, generated root evaluation/input ledgers, the currently valid integrated programme synthesis, and compiled PDFs.

Chat-only mathematics is not canonical. A claim used in output must appear in a file with a stable path and hash.

## Why approach and statement registries are separate

An approach family is a mechanism: for example, a monotonicity formula, deformation argument, spectral sequence, minimal counterexample, or probabilistic construction. A statement is a logical proposition. Several families may attack one statement; one family may generate many statements. Keeping them separate prevents superficial reformulations from masquerading as methodological diversity.

## Why rounds are immutable and may overlap

Round numbers identify durable research streams, not a requirement that the previous round finish first. Several rounds may overlap, but every team has unique paths and each critic verdict is tied to an exact proof hash. Once a round has entered critique, mathematical edits create a new canonical snapshot. Preserve the earlier review as historical evidence. This prevents acceptance from drifting across revisions.

## Independence boundary

During early discovery, the proposal assigns both blind and source-informed tracks. A blind team receives only:

- the authoritative problem and contract;
- the definitions and explicitly declared baseline, not the full favored-source dossier;
- its own family remit;
- a required output contract.

It does not receive another team's files, route rankings, or the root's favored approach. Source-informed teams may inspect the full literature corpus but not blind-team outputs. After the release checkpoint, teams exchange immutable typed mathematical objects with assumptions, hashes, evidence states, falsification tests, and independent recipient evaluations.

## Consensus is not voting

A theorem survives when:

1. it has an exact statement and assumptions;
2. a complete proof or exact authoritative theorem supports every essential claim;
3. independent agents check the inferences and source scope;
4. attempts to refute critical claims fail for documented reasons;
5. no fatal or major objection remains;
6. a fresh critic accepts the same proof hash.

One verified counterexample or circular dependency defeats any majority.

## Failure and salvage

A failed proof round may still yield:

- a verified auxiliary lemma;
- a rigorous counterexample to a candidate statement;
- a sharper necessary condition;
- a no-go theorem for an approach family;
- a source-scope correction;
- a formalized bounded lemma;
- a precise theorem-strength blocker.

Promote only items that independently pass the proof gates. Store all other value in the portfolio frontier and research trace.
