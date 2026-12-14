# Subagent Routing

The main agent is the coordinator. It should not spawn another coordinator. It owns the goal contract, trace folders, evidence merge, accept/reject decisions, and final claim.

## Evidence coverage

Cover the following relevant evidence needs. These are review concerns, not a requirement for one subagent per concern:

- Reference pressure: source, data, repo, literature, or artifact exploration.
- Critic pressure: blocker search against the goal contract and current evidence.
- Validator pressure when the loop claims a metric, proof, build, model, or paper artifact.

## Specialist Roles

When delegation is authorised, use specialists for concrete independent work based on risk. Inherit configured model settings. Possible remits:

- Resource resolver for missing datasets, papers, APIs, compute, instruments, credentials, or algorithms.
- Experiment designer before expensive tests or when controls/sample sizes are unclear.
- Measurement statistician when metrics, uncertainty, denominators, repeated runs, or statistical conclusions matter.
- Domain scientist when domain assumptions, standards, safety margins, or protocols matter.
- Mathematician when equations, proof obligations, estimators, models, or notation affect the claim.
- Reproducibility archivist before acceptance or finalization.
- Safety and ethics reviewer for physical, biomedical, human-subject, personal data, hazardous, environmental, legal, or dual-use work.
- Assumption-challenging or lateral exploration when it can produce a discriminating test.

## Prompt Discipline

For mathematics, include the [radical honesty instruction](../../discover-prove-math/references/research-loop.md#radical-honesty-between-agents). Keep independent work isolated until its first report. Then have the agents exchange the objection and response directly or relay both sides where permitted. If neither is possible, report the missing reply. Record the recheck or remaining gap.

Use `scripts/prepare_subagent_prompt.py` when possible. Give each subagent:

- Current loop folder.
- Active contract snapshot.
- Exact target artifact.
- Exact question.
- Evidence to inspect.
- Required output format.

Do not ask for encouragement. Ask for blocker findings, missing evidence, alternative branches, or `PASS` only when justified.
