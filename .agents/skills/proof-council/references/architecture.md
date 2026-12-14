# Architecture

## Purpose

For the upstream division of work see [ETH SRI, ProofCouncil, author–critic workflow, lines 55–175](https://github.com/eth-sri/proof-council/blob/1fcd5e51df23a3e458048da8c3b51da3a739ca50/configs/workflows/author_critic.yaml#L55-L175) and the [local reading procedure](round-protocol.md). This document describes the local adaptation. Its roles, file contracts and acceptance requirements are local choices.

ProofCouncil preserves the original Author–Critic–Council–Compute architecture while replacing provider API calls with Codex-native subagents. The parent Codex thread is the workflow engine; the filesystem is the durable state; deterministic scripts are the gatekeeper.

## Mapping from the original design

| Original component | Codex-native component | Preserved property | Adaptation |
|---|---|---|---|
| Author | Several independent author teams plus a consensus chair | Iterative proof construction | Each team has a chaotic jester and writes isolated artifacts before cross-pollination |
| Critic | Expertise-routed continuity and fresh teams plus a fresh final critic | Independent proof acceptance | One team tracks repairs, other teams resist anchoring, and selected claims may be tested in Lean |
| Advisory Council | Parallel council agents | Strategy diversity and external questions | Council can formulate direct questions to the user and a detailed TeX memorandum |
| Compute Worker | Codex compute subagent | Persistent technical work | Uses local code/CAS and Wolfram MCP when available |
| Workflow Python | Parent Codex thread following SKILL.md | State transitions and orchestration | No provider SDK or API calls |
| Persistent workspace | Problem and round directories | Artifact-centred memory | Every round is immutable after completion except manifest finalization |
| Compile gate | Deterministic validation script | Artifact correctness | Adds Lean and claim-map checks |
| Staged continuation | Round folders and state.json | Adaptive effort | Start a new round only when unresolved issues remain and progress is plausible |

## Control plane and data plane

### Control plane

The parent Codex thread:

- interprets the user's task;
- chooses the operating profile;
- starts and waits for subagents;
- enforces independence and phase order;
- asks user questions;
- decides whether to open another round;
- invokes deterministic scripts;
- promotes only accepted rounds.

Subagents do not recursively redesign the workflow. They execute bounded roles and return a short summary plus files.

### Data plane

The problem directory stores:

- authoritative problem and context;
- immutable per-round evidence;
- canonical answer and notes for each round;
- criticism and formalization records;
- council questions and user answers;
- compute inputs and outputs;
- deterministic gate reports;
- the best accepted or best-known round.

The parent chat should contain decisions and summaries, not the full research trace. Long mathematics belongs in files.

## State machine

```text
INITIALIZED
    |
    v
ROUND_CREATED
    |
    v
AUTHOR_INDEPENDENT
    |
    v
AUTHOR_CROSS_POLLINATION
    |
    v
AUTHOR_CONSENSUS
    |
    +--------------------------+
    |                          |
    v                          v
CRITIC_INDEPENDENT      COUNCIL / COMPUTE
    |                          |
    +-------------+------------+
                  v
        CRITIC_CROSS_POLLINATION
                  |
                  v
          CRITIC_CONSENSUS
             /    |     \
            /     |      \
           v      v       v
       REVISE  AWAIT_USER  PROVISIONAL_ACCEPT
           |      |              |
           |      v              v
           |  USER_ANSWER   FRESH_CRITIC
           |      |          /       \
           +------+     REVISE       ACCEPT
                               \       /
                                v     v
                           DETERMINISTIC_GATE
                               /       \
                            FAIL       PASS
                             |           |
                             v           v
                         NEXT_ROUND   PROMOTED
```

## Why round directories rather than one mutable workspace

Round directories provide:

- reproducibility: every verdict refers to an exact proof snapshot;
- regression protection: later rounds cannot erase a better earlier proof;
- provenance: computations and formalizations remain tied to the claim version they tested;
- clean fresh review: a critic can receive one canonical snapshot without accumulated discussion;
- human auditability: a researcher can compare how the argument evolved.

Do not overwrite previous-round canonical files. Copy only the relevant snapshot into the next round's `input/previous/` directory.

## Why separate team folders rather than shared editing

Parallel agents are reliable for independent exploration and checking but risky when several edit the same document. Every team therefore has a nested gather step: members write unique files, then a team chair serially writes team-level artifacts while remaining blind to other teams. Cross-pollination begins only after all team chairs finish. A global chair then writes one canonical synthesis serially.

## Consensus is not voting

A mathematical claim is accepted through an evidence rule:

1. a precise statement and assumptions are recorded;
2. a proof, exact computation, or authoritative result supports it;
3. another agent checks the use and dependencies;
4. objections are resolved or retained as fatal;
5. formal verification is mapped exactly when used;
6. dissent is preserved.

A 4–1 vote cannot rescue a false or unproved claim. One valid counterexample defeats consensus.

## Fresh critic boundary

The fresh critic is intentionally isolated from prior reviews. It reads the problem and canonical answer, not the team's social history. This is the Codex equivalent of the original forced-fresh promotion and is mandatory after provisional acceptance.

## Failure and salvage

When a round fails:

- preserve its compiling answer if useful;
- record exact fatal issues and acceptance tests;
- begin the next round from the best prior canonical proof, not necessarily the latest prose;
- import only verified progress;
- never conceal a failed Lean check or contradictory computation.

When the run stops without acceptance, copy the best compiling round to `best/` only as `best-known`, not `accepted`, and disclose all unresolved issues.
