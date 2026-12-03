# Setup and Invocation

Use this guide only for native recorded-workspace setup. Reuse an existing setup. Examples of model, concurrency, or service configuration are optional; do not change global settings or install project agents solely to follow an example. Inherit current settings and preserve user/project overrides.

## Install the skill

For a repository-scoped installation, place the `proof-council` folder at:

```text
<repo>/.agents/skills/proof-council/
```

For a user-scoped installation, place it at:

```text
~/.agents/skills/proof-council/
```

Restart Codex if the skill is not detected.

## Install custom project agents

From the repository root, run:

```bash
python .agents/skills/proof-council/scripts/install_project_agents.py \
  --project-root .
```

This copies templates into `.codex/agents/` without overwriting existing files. Use `--overwrite` only after reviewing local changes.

The skill can fall back to ordinary subagents with role-specific prompts if custom agents are not installed, but the custom files make routing more consistent.

## Configure concurrency

Add or merge the following into `.codex/config.toml` or the relevant user configuration:

```toml
[agents]
max_concurrent_threads_per_session = 12
```

Lower this value on constrained machines or for small problems. Do not spawn more agents merely because the limit permits it.

## Configure Wolfram MCP

Add:

```toml
[mcp_servers.wolfram]
url = "https://services.wolfram.com/api/mcp"
bearer_token_env_var = "WOLFRAM_MCP_SERVICE_API_KEY"
required = false
tool_timeout_sec = 180
```

Set the Wolfram MCP subscription key in the shell environment, then check:

```bash
export WOLFRAM_MCP_SERVICE_API_KEY="<your-key>"
codex mcp list
```

The server is optional for the general workflow but required for tasks explicitly designated as Wolfram tasks.

## Local mathematical tools

Recommended optional executables:

```text
latexmk or pdflatex
pdfinfo
lean and lake
python
sage
gap
singular
gp
```

The validation script reports missing tools. It does not install packages or download dependencies.

## Invocation examples

### Solve a difficult problem

```text
$proof-council Solve the problem in problem.tex. Use the deep profile, preserve all failed
approaches, and produce a rigorous research-style answer.tex.
```

### Repair a proof

```text
$proof-council Audit and repair draft.tex. Use independent algebraic-geometry author teams,
critics with finite-morphism and commutative-algebra expertise, and Lean only for bounded
formalizable lemmas.
```

### Referee without rewriting

```text
$proof-council Referee paper.tex. Run critic teams and a fresh critic, but do not replace the
author's proof. Produce critic_report.tex and user_questions.tex where clarification is needed.
```

## Recommended profiles

| Profile | Author teams | Critic teams | Max rounds | Lean tasks/round | Typical use |
|---|---:|---:|---:|---:|---|
| focused | 2 | 2 | 2 | 1 | One difficult lemma or proof repair |
| standard | 3 | 3 | 5 | 2 | Research-level problem with several viable routes |
| deep | 4 | 5 | 10 | 2–3 | Open-ended or high-stakes mathematical research |

Profiles are guidance, not a mechanical requirement. Reduce fan-out when teams converge or when additional agents would duplicate work.

## No provider API configuration

Do not add `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`, or model-provider SDK configuration to this skill. Codex owns model execution and subagent orchestration. The only external integration described here is a tool connection through MCP, with authentication managed by Codex.
