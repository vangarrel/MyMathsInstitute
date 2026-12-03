# Setup and Invocation

Use this guide only for native recorded-workspace setup. Reuse an existing setup. Examples of model, concurrency, or service configuration are optional; do not change global settings or install project agents solely to follow an example. Inherit current settings and preserve user/project overrides.

## Install the skill

Repository scope:

```text
<repo>/.agents/skills/discovery-proofs/
```

User scope:

```text
~/.agents/skills/discovery-proofs/
```

Restart Codex if discovery does not refresh automatically.

## Install custom agents

From the repository root:

```bash
python .agents/skills/discovery-proofs/scripts/install_project_agents.py \
  --project-root .
```

This copies agent TOML files to `.codex/agents/` without overwriting existing files unless `--overwrite` is supplied.


## Initialize a problem and select a round

```bash
python .agents/skills/discovery-proofs/scripts/init_problem.py \
  --root discovery-proofs/problems --problem-id <id> \
  --title "<title>" --problem-file <path> \
  --root-agent-name <field-matched-name> --root-field "<mathematical field>" \
  --root-model <highest-available-model> --root-reasoning-effort <highest-available-effort> \
  --profile deep
python .agents/skills/discovery-proofs/scripts/round_proposal.py new \
  --problem-dir discovery-proofs/problems/<id> --proposal-file <proposal.json>
python .agents/skills/discovery-proofs/scripts/round_proposal.py endorse \
  --problem-dir discovery-proofs/problems/<id> --proposal-id RP0001 \
  --kind relevance --verdict endorse --agent <reviewer-A> --reason "<reason>"
python .agents/skills/discovery-proofs/scripts/round_proposal.py endorse \
  --problem-dir discovery-proofs/problems/<id> --proposal-id RP0001 \
  --kind novelty --verdict endorse --agent <reviewer-B> --reason "<reason>"
python .agents/skills/discovery-proofs/scripts/round_proposal.py select \
  --problem-dir discovery-proofs/problems/<id> --proposal-id RP0001 \
  --selected-by <root> --reason "<portfolio reason>"
python .agents/skills/discovery-proofs/scripts/start_round.py \
  --problem-dir discovery-proofs/problems/<id> --proposal-id RP0001
```

Additional diverse rounds may start before earlier rounds finish. Each proposal owns one primary mechanism, internal variants, orchestrator, resources, milestones, kill criteria, grace opportunity, and unique team paths. It must compare itself with every active round.

Register a mathematical milestone review, then close a non-successful round only after root review and its grace opportunity:

```bash
python .agents/skills/discovery-proofs/scripts/review_round.py \
  --round-dir discovery-proofs/problems/<id>/rounds/round-NNN \
  --review-file <checkpoint-review.json>
python .agents/skills/discovery-proofs/scripts/close_round.py \
  --round-dir discovery-proofs/problems/<id>/rounds/round-NNN \
  --status <irrelevant|unproductive|blocked|superseded> \
  --reason "<mathematical diagnosis>" --salvage-note "<durable salvage>" \
  --closed-by <root-working-name> --grace-period-observed \
  --checkpoint-review <checkpoint-review.json>
```

Both successful promotion and non-successful closure return `review_checkpoint`. Reread the generated handoff and current goal, reconcile live state, then record checkpoint review before the next launch. Host compaction is optional:

```bash
python .agents/skills/discovery-proofs/scripts/round_compaction.py acknowledge \
  --round-dir discovery-proofs/problems/<id>/rounds/round-NNN \
  --acknowledged-by <root-working-name> --checkpoint-reviewed
```

## Configure concurrency

A deep run benefits from:

```toml
[agents]
max_concurrent_threads_per_session = 16
```

Lower the limit on constrained systems. Use waves rather than reducing approach diversity.

## Optional Wolfram MCP

```toml
[mcp_servers.wolfram]
url = "https://services.wolfram.com/api/mcp"
bearer_token_env_var = "WOLFRAM_MCP_SERVICE_API_KEY"
required = false
tool_timeout_sec = 180
```

Check with `codex mcp list`. The workflow must continue with local tools when Wolfram is unavailable unless the user made it essential.

## Recommended local executables

```text
python 3.11+
latexmk or pdflatex
pdfinfo
lean and lake (optional)
sage, gap, singular, pari-gp, or other domain CAS (optional)
git (recommended)
```

## Invocation examples

### Open-ended problem

```text
$discovery-proofs Investigate the problem in problem.tex. Use a deep portfolio,
download relevant arXiv sources, and output every verified supporting theorem as a
standalone compiled proof. Do not collapse to one route before independent discovery.
```

### Functional specification

```text
$discovery-proofs Find a mathematical construction satisfying conditions (A)–(F) in
specification.md. A solution must include proofs that all six conditions hold. Explore
at least six distinct mechanism families and preserve rigorous no-go results.
```

### Proof-oriented research program

```text
$discovery-proofs Use the supplied literature and suggested methods, but independently
search for alternatives. Produce a collection of rigorous TeX proofs that discharge
proper dependencies toward the target, plus a solution.tex only if the target itself
passes fresh criticism.
```

## Validation

Validate the skill bundle:

```bash
python .agents/skills/discovery-proofs/scripts/validate_skill.py
```

Run the deterministic self-test:

```bash
python .agents/skills/discovery-proofs/scripts/self_test.py
```
