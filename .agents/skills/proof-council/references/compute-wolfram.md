# Compute Worker and Wolfram

## Role

The compute worker handles bounded technical tasks whose noisy intermediate output should stay outside the parent thread. Typical tasks include:

- exact symbolic simplification;
- solving algebraic or differential equations in special cases;
- integer, combinatorial, or graph enumeration;
- Gröbner-basis and elimination experiments;
- asymptotic series and recurrence exploration;
- numerical stress tests and extremal searches;
- checking constants, signs, dimensions, and examples;
- querying structured mathematical knowledge;
- retrieving and organizing relevant literature when permitted.

## Wolfram access

Configure the Wolfram MCP server under the name `wolfram`. The compute custom agent also contains a non-required Wolfram server layer so the rest of the workflow can proceed when authentication is unavailable.

Recommended project or user configuration:

```toml
[mcp_servers.wolfram]
url = "https://services.wolfram.com/api/mcp"
bearer_token_env_var = "WOLFRAM_MCP_SERVICE_API_KEY"
required = false
tool_timeout_sec = 180
```

Set `WOLFRAM_MCP_SERVICE_API_KEY` in the shell environment and verify the connection with `codex mcp list`.

Do not place credentials in the skill, repository, prompts, or logs.

## Task contract

Every compute task must specify:

- exact mathematical question;
- assumptions and parameter domain;
- desired exact versus numerical output;
- acceptable tools;
- output directory;
- stopping condition;
- how the result will be checked;
- which natural-language claim it supports or attacks.

## Required artifacts

```text
compute/tasks/task-XX/
├── task.md
├── inputs/
├── code/
├── raw/
├── result.json
└── report.tex
```

For Wolfram work, store a faithful textual representation of the query, assumptions, and returned result under `raw/`. Do not store authentication data.

Recommended `result.json`:

```json
{
  "schema_version": 1,
  "task_id": "task-01",
  "claim_ids": ["C12"],
  "method": "wolfram|python|sage|gap|singular|pari-gp|other",
  "exact": true,
  "reproducible": true,
  "status": "supports|refutes|inconclusive|tool_failure",
  "summary": "...",
  "commands_or_queries": ["..."],
  "artifact_paths": ["..."],
  "independent_check": "passed|failed|not_attempted"
}
```

## Verification hierarchy

Prefer, in order:

1. exact symbolic result with independently checked assumptions;
2. exhaustive computation over a proven finite domain;
3. two independent CAS or code implementations;
4. one exact implementation plus hand verification of representative cases;
5. high-precision numerical evidence with error control;
6. exploratory numerical evidence.

Levels 5 and 6 normally do not prove a theorem.

## Interpretation rules

- A counterexample found by exact computation is decisive after input and domain verification.
- A symbolic identity is useful only if branch conditions, denominators, and parameter assumptions are checked.
- A Wolfram simplification may introduce genericity conditions; record them.
- Numerical equality is not exact equality.
- An empty search proves nonexistence only when the search domain is exhaustively and correctly characterized.
- Literature metadata is not proof that a cited theorem has the required hypotheses; read the source when available.

## Fallbacks

If Wolfram is unavailable:

- use local Python, SageMath, GAP, Singular, PARI/GP, or another installed tool;
- split the question into smaller exact checks;
- record `tool_failure` and the fallback used;
- never invent an MCP response.
