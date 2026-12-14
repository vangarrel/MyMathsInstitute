# Recorded programmes

Use this reference for a programme using the bundled trace scripts. Follow the current project's contract. For the reasoning behind the record format, see the [design background](literature-foundations.md).

Use this skill for goal-seeking work where the path is uncertain and progress must be measured. It applies to all branches of science, not only robotics, CS, or ML. A loop may involve wet-lab planning, field measurements, simulation, numerical analysis, theorem work, literature synthesis, policy analysis, paper writing, instrument calibration, design studies, or software systems.

The core cycle is:

```text
clarify -> initialize -> orient -> research -> hypothesize -> implement -> test -> verify -> critique -> commit -> decide -> repeat or finish
```

The loop does not accept smoke results as final evidence unless the goal contract explicitly says a smoke run is enough. Smoke runs check plumbing. Accepted improvement needs the strongest feasible direct verification, on real data or real artifacts, with a stated denominator and reproducible path.

## First Turn Rule

Begin with intake: extract the goal contract from the request and existing context, state useful defaults, and proceed with work already authorized. Ask concise questions only when missing information materially affects success criteria, assumptions, resources, or the deliverable. Do not require a separate approval turn when the user has already supplied enough information to act.

For sustained mathematical work, use the [research interview and updates](../../discover-prove-math/references/steering.md) during intake and at decisions. Begin new research with `labyrinth-exploration`, then `moonshot-math-research`, then `discover-hidden-math-structure`. Recover earlier failures, try different mechanisms and test an explanation on another example before scaling up. Put the agreed outcome and any pending choice in the existing contract or checkpoint. Return each team's progress and the mathematical significance of milestones in the main chat. An index update alone cannot convey a decision to the researcher.

The intake must resolve or propose defaults for:

- Research or engineering question.
- Measurable success condition.
- Direct metric and guardrail metrics.
- What counts as a full run rather than a smoke run.
- Allowed data, tools, citations, cost, time, safety limits, and compute limits.
- Expected final artifact, such as code, report, paper, table, model, dataset, protocol, proof, or decision ledger.

Record provisional choices that preserve the agreed question and success criterion. If an unanswered question would change the theorem, the permitted assumptions or the authorised resources, keep that branch open and continue work that is independent of the answer.

## Recorded-format contract

1. Start with intake and a proposed goal contract.
2. Initialize records with the loop scripts, or manually create the same structure if scripts cannot run.
3. State the user's goal in one precise sentence before Loop 1.
4. Define success metrics, guardrail metrics, non-goals, forbidden shortcuts, and accepted evidence types.
5. Define the full-run gate before optimizing any proxy.
6. Use real datasets, real artifacts, real literature, or real measurements. Do not invent data unless the goal contract explicitly allows synthetic data.
7. Keep root `data/` for datasets and source-data manifests. Do not copy large datasets into loop traces.
8. Keep root `results/` for main goal-level outputs. Loop traces store only loop-specific evidence, small snapshots, plots, logs, references, and manifests pointing to main data and results.
9. Keep a small global index, but put detailed records inside per-loop trace folders.
10. Each loop folder must contain a visible `_description` file whose filename is 50 characters or less.
11. Every substantive loop must have commands or methods, evidence, references, metrics, verification, reviewer pressure, and a verdict.
12. Every accepted improvement must be quantified against a baseline, prior loop, target threshold, or explicit acceptance gate.
13. Every recorded loop ends with validation; commit when the project workflow calls for it.
14. Rejected and superseded loops stay readable. Never delete or rewrite history to make the path look cleaner.
15. Missing datasets, APIs, papers, credentials, compute, or algorithms trigger a resource-resolution loop before declaring a blocker.
16. Prefer local and open-source tooling when possible. If an API is missing, look for local libraries, local models, open implementations, formal tools, or reproducible substitutes.
17. Use GPU or other accelerators when they are available and materially beneficial. Record compute profile and fallback reason.
18. End only when every goal condition is directly verified, or a concrete blocker remains after recorded resolution attempts.

## Required Root Layout

The default output root is the current repository. If no convention exists, create:

```text
records/
  ACTIVE_CONTRACT.yaml
  INDEX.md
  index.html
  FRONTIER.md
  TODO.md
  TODO_COMPLETED.md
  RESOURCE_LEDGER.md
  DATA_LEDGER.md
  RESULTS_LEDGER.md
  COMPUTE_PROFILE.json
data/
  README.md
  manifests/
  raw/           # git ignored by default
  downloads/     # git ignored by default
  cache/         # git ignored by default
results/
  README.md
  index.json
  current/       # small current artifacts can be tracked
  runs/          # large/mutable runs git ignored by default
traces/
  loop_0000_initialization/
  loop_0001_short_slug/
```

`records/INDEX.md` and `records/index.html` are maps. They must not become giant histories. The full chronological history lives in numbered loop folders. A user should be able to open one loop folder and see what was tried, why, which data were used, which metrics changed, which claims were accepted or rejected, and how to reproduce the loop.

## Required Loop Folder Layout

The [loop folder schema](loop-folder-schema.md) gives the manifest and metric fields for reading or reconstructing a trace.

Each loop folder should contain:

```text
loop_NNNN_short_slug/
  _short_slug
  manifest.json
  goal_contract_snapshot.yaml
  loop.md
  metrics.json
  evidence_ledger.csv
  reference_log.md
  resource_log.md
  decision_log.md
  reviewer_log.md
  verification.md
  compute_profile.json
  main/
  agents/
  research/
  literature/
  latex/
  scripts/
  data_refs/
  results_snapshots/
  figures/
  logs/
  checks/
  artifacts/
  branches/
```

Use `data_refs/` for dataset manifests, source references, hashes, query notes, or DOI/URL records. Use `results_snapshots/` for small loop-specific outputs that help humans and later agents understand the loop, such as expected-vs-output images, compact plots, ablation tables, or rendered excerpts. Large datasets and large run products stay in root `data/` and `results/`.

## Required Scripts

Use scripts before manual records when they are available:

- `scripts/init_autoresearch_goal.py`: creates root records, root data/results areas, `.gitignore` snippet, Loop 0, metric schema, ledgers, and HTML index.
- `scripts/start_autoresearch_loop.py`: creates the next `traces/loop_NNNN_slug/`, snapshots the active contract, records start git state, and writes compute profile.
- `scripts/record_metric.py`: appends direct or guardrail metrics to `metrics.json`.
- `scripts/record_evidence.py`: appends claim-to-evidence rows to `evidence_ledger.csv`.
- `scripts/register_dataset.py`: registers or downloads real datasets into root `data/` and writes dataset manifests. It does not generate fake data.
- `scripts/link_result.py`: registers main goal-level outputs under root `results/` and links them to the current loop.
- `scripts/snapshot_artifact.py`: copies small important snapshots into loop traces with size caps.
- `scripts/probe_compute.py`: records CPU, memory, GPU, and framework availability.
- `scripts/resolve_resource.py`: records missing data/API/paper/tool/compute resolution attempts and open-source fallback routes.
- `scripts/prepare_subagent_prompt.py`: creates deterministic prompts for reference, critic, validator, math, statistician, resource, or archive roles.
- `scripts/branch_from_loop.py`: turns an idea or unresolved branch into a traceable child branch.
- `scripts/validate_autoresearch_loop.py`: fails accepted loops that lack metrics, verification, references, reviewer pass, full-run evidence, or trace provenance.
- `scripts/finish_autoresearch_loop.py`: records verdict, hashes artifacts, validates, updates HTML index, and optionally commits.
- `scripts/update_loop_index.py`: regenerates `records/index.html` from loop manifests and metrics.
- `scripts/make_loop_ro_crate.py`: writes lightweight RO-Crate style metadata for a loop folder.

If scripts cannot run, reproduce their file structure manually and log the blocker in `resource_log.md` and `verification.md`.

## HTML Index Rule

Refresh `records/index.html` after initialisation, loop start and loop finish. It displays the manifests and metrics kept in the numbered loop folders. The [HTML index instructions](html-index.md) give the regeneration command.

## Metrics And Evidence

Recorded quantitative goals need at least one direct metric. Mathematical records use exact obligations and proof evidence; any counts are navigation only. Good metric records include:

- Name and direction: maximize, minimize, target, pass-fail, equivalence, or non-inferiority.
- Unit.
- Baseline or prior-loop value.
- Target threshold.
- Observed value.
- Denominator or sample size.
- Uncertainty, interval, repeated-run spread, or reason unavailable.
- Data source or artifact path.
- Computation command or measurement method.
- Full-run or smoke-run status.
- Guardrail impact.

For non-computational science, use the same discipline. Metrics may be calibration error, assay yield, measurement repeatability, protocol completion, field sampling coverage, literature inclusion count, inter-rater agreement, theorem obligations discharged, expert-review blocker count, cost per specimen, safety incidents, or reproducibility across instruments.

## Real Data And Resource Resolution

Do not create fake data to make a loop pass. If data are required and missing, start a resource-resolution loop:

1. Define the data need, target variables, scope, license, and acceptance gate.
2. Search for public datasets, source repositories, government data, instrument exports, supplementary material, benchmarks, or domain archives.
3. Register candidate datasets with `register_dataset.py` and record hashes, licenses, limitations, and expected use.
4. If a paper is paywalled, search for arXiv, institutional repositories, author copies, preprints, accepted manuscripts, code repositories, datasets, or review articles.
5. If an API is unavailable, look for local libraries, command-line tools, open-source implementations, local models, formal packages, or a reproducible substitute.
6. If compute is insufficient, downscale only for smoke or pilot tests. Accepted full-run claims need the declared full-run gate or a documented final-proof substitute.
7. If no valid resource exists after recorded attempts, use `blocked` or `continue`, not `accept`.

## Full-Run Discipline

Smoke runs are useful but limited. They can check that code executes, a protocol is feasible, a prompt is well formed, or an instrument path is connected. A smoke run cannot prove an improvement unless the contract says so.

Before accepting a loop, require the declared full-run gate. Examples:

- ML: real dataset, declared split, full training or declared budget, leakage check, guardrail metrics, and untouched final target when development evidence shaped later loops.
- Robotics: complete scenario set, repeated trials, failure classes, timing, safety margin, and clear hardware or simulation boundary.
- Wet lab: declared protocol, sample count, batch controls, reagent lot notes, negative and positive controls, and statistical gate.
- Literature review: reproducible search query, databases, inclusion and exclusion criteria, deduplication, extraction table, and unresolved-source list.
- Numerical science: mesh or timestep convergence, unit checks, baseline comparison, sensitivity analysis, and reproducible environment.
- Theory and mathematics: definitions, theorem statement, proof obligations, counterexample search, formal or independent checks when feasible, and notation consistency.
- Paper writing: claim ledger, compiled output, citation support, figure/table checks, reviewer blocker closure, and final PDF/source synchronization.

When a full run is impossible, the verdict is `blocked` or `continue`, not `accept`.

## Loop Phases

### 0. Intake And Goal Contract

Extract and record the contract; ask only material clarifying questions. Record provisional assumptions for nonblocking choices. The contract must include goal, metrics, full-run gate, guardrails, non-goals, allowed data, required references, expected artifacts, safety limits, compute expectation, and final verification.

### 1. Initialize

Run `init_autoresearch_goal.py` or create the same files manually. Start with `loop_0000_initialization`. Commit initialization if git is available and allowed.

### 2. Orient

Read `records/ACTIVE_CONTRACT.yaml`, `records/FRONTIER.md`, prior loop folders, TODOs, and relevant source artifacts. Restate the current frontier and direct verification hierarchy. Identify missing data, APIs, papers, tools, compute, or approvals.

### 3. Research And Resource Resolution

Search current literature, docs, repo history, datasets, diagnostics, and artifact metadata when the next hypothesis needs it. Prefer primary sources and direct project evidence. If a resource is missing, create a resource-resolution entry and pursue open-source or local alternatives before declaring a blocker.

For literature loops, record database/source, query string, search date, records found, records screened, records included, exclusion rule, and unresolved sources.

### 4. Hypothesize

Write one concrete hypothesis per loop when possible:

- What should change?
- Which goal condition should improve?
- What evidence would accept it?
- What evidence would reject it?
- What guardrail could regress?
- What is the smallest useful smoke or pilot test?
- What is the full-run gate?

### 5. Implement Or Run

Execute the planned method on real artifacts. Use GPU or other accelerators when beneficial. Record commands, environment, data manifests, result paths, and logs. Keep main outputs in root `results/`. Copy only small significant snapshots into the loop trace.

### 6. Verify

Run the strongest direct verification available for the exact goal condition. Use validators before interpreting metrics when leakage, stale evidence, contract drift, or dependency confusion is possible. For writing artifacts, build or render and inspect outputs, not only source diffs. For mathematical artifacts, check notation, assumptions, proof obligations, edge cases, and formal or independent validation when feasible.

### 7. Critique

Before accepting substantive work, use at least reference pressure and critic pressure. Critique must check goal alignment, evidence quality, references, data provenance, denominator, uncertainty, leakage, reproducibility, guardrails, stale context, and final-claim risk. Praise-only reviews do not count.

### 8. Decide

Use explicit verdicts:

- `accept`: improves or satisfies a goal condition and passes required validators.
- `reject`: misses the target, regresses guardrails, violates constraints, overfits, or lacks direct evidence.
- `continue`: useful but incomplete, with a concrete next loop.
- `blocked`: a specific missing dependency, credential, artifact, infrastructure, approval, or decision prevents stronger proof after recorded resolution attempts.

Rejected loops remain in history with reason. Accepted loops must point to artifacts, commands, metrics, reviewer passes, and provenance needed to reproduce them.

### 9. Commit And Index

At loop end, validate and update the index. Commit according to the project workflow; otherwise keep a reproducible artifact snapshot.

### 10. Summarize And Branch

Update `records/FRONTIER.md` at intervals. Summaries must preserve accepted path, rejected paths, open risks, current best metric, and next candidate queue. Use `branch_from_loop.py` for ideas that should not contaminate the main path but may become useful later.

## Subagent Routing

The main agent is the coordinator. It owns the goal contract, records, routing, evidence merge, accept/reject decisions, and final claim. Subagents provide evidence, not authority.

If allocating workers, consult the [role descriptions](agents/) for the work being assigned. The available roles include the following.

- Reference explorer: sources, adjacent evidence, datasets, repo history, overlooked branches.
- Resource resolver: missing data, API, paper, algorithm, compute, or tool fallback routes.
- Experiment designer: controls, sample size, full-run design, rejection gates.
- Measurement statistician: metrics, uncertainty, denominators, repeated-run spread, statistical validity.
- Domain scientist: domain assumptions, protocols, standards, physical or biological constraints.
- Builder or writer: bounded implementation, analysis, paper section, or artifact.
- Validator: direct verification, reproduction, no-cheating checks, build/render checks.
- Critic reviewer: severe blocker search and failure modes.
- Reproducibility archivist: trace completeness, hashes, commands, environment, replay path.
- Mathematician: definitions, notation, derivations, proof obligations, assumptions, symbolic consistency.
- Safety and ethics reviewer: physical, biomedical, human-subject, privacy, legal, environmental, and dual-use risks.
- Summarizer: frontier compression without losing rejected evidence.
- Socratic jester: assumption-breaking questions.
- Chaotic jester: lateral, cross-domain, inverted, or representation-changing proposals.

Call the mathematician when a loop introduces or materially changes equations, theorem statements, physical models, statistical estimators, objective functions, proof sketches, or when a strong result needs clean mathematical reporting. Do not spawn it for every minor failed trial. Use it after notable improvements, before publication, or when the agent judges the math is part of the evidence.

Use an assumption-challenging or lateral role when it can produce a concrete discriminating test. Convert jester ideas to testable branches or explicit rejections.

## Paper, Report, And Literature Loops

When a loop writes scientific text, use `$evidence-backed-paper-review` if available. Use `write-rising-sea-mathematics` when mathematical proof construction or audit needs specialist guidance; otherwise brief the reviewer on the relevant notation, equations, figures, and evidence directly.

Every paper loop needs source and rendered evidence when possible. Store LaTeX or Markdown under `latex/` or `research/`, compiled PDFs or rendered outputs under `artifacts/`, build logs under `logs/`, claim mappings in `evidence_ledger.csv`, and small key figures or tables in `results_snapshots/` or `figures/`.

## Mathematical research and nested workflows

For sustained mathematical discovery with proof development and Lean checks, use `discover-prove-math` when available. Keep a single outer controller: loop-goal owns the contract, resource constraints and overall decision; discovery routes and proof-council checks supply bounded artifacts and evidence. Do not initialize competing goal records or treat a proof-council round acceptance as programme completion.

In theorem work, use exact obligations and logical scope as direct evidence. An accepted supporting lemma can count as progress while the target remains unresolved. Record the denominator of essential obligations; counts never substitute for a missing proof. Keep mathematical truth status, build status, formal coverage and publication readiness separate. If a formal check fails because of syntax, library availability or time, the mathematical claim is not thereby refuted.

## Completion Claim

Before claiming completion:

1. Run final direct verification.
2. Confirm every direct metric and guardrail passed.
3. Confirm evidence ledger supports every final claim.
4. Confirm no reviewer blockers remain unresolved.
5. Confirm full-run evidence was used, not only smoke evidence.
6. Confirm final artifacts can be found from `records/index.html` and `records/INDEX.md`.
7. Confirm the reproducible snapshot; report commit state when relevant to the project.
8. Preserve rejected, blocked, and superseded traces.

Final response must report the goal, accepted path, rejected or superseded paths, exact verification run, actual result and its scope, evidence location, relevant commit state, and residual risk.

## Anti-Patterns

- Starting optimization without an explicit goal contract or silently inventing material assumptions.
- Accepting a smoke run as final proof without contract permission.
- Optimizing an easy proxy while the direct metric is undefined.
- Mixing many hypotheses in one loop and then claiming causality.
- Using fake data, invented citations, or unverified metrics.
- Copying large datasets into every trace folder.
- Letting global logs become giant walls of text.
- Deleting failed loops or rewriting old ledgers.
- Treating reviewer praise as validation.
- Treating a build pass as scientific proof.
- Stopping at a missing API, paper, dataset, or tool without trying open-source or local alternatives.
- Claiming acceptance without the recorded evidence required by the project contract.
- Ignoring branches that may become useful later.
