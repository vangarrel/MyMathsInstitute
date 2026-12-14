# Checking a copy of the research kit

From the folder containing the front-page README, run

```sh
python3 scripts/check.py
```

On Windows, `py -3 -X utf8 scripts/check.py` uses the Python launcher. Python 3.11 or later suffices for this check. It uses the standard library and runs offline.

The check verifies that the full prompt, short brief and steering guide open new research with Labyrinth, Moonshot and Discover hidden mathematical structure in that order. It resolves skill names in the template, checks the maths skill entries and local links, runs the [period calculation](../examples/plane-period/README.md) and validates two research maps. The second map deliberately has an open geometric comparison. A map can be internally consistent while a claim in it remains unresolved. [Open comparison](../.agents/skills/labyrinth-exploration/examples/equivariant-pushforward/map.json)

GitHub also runs the bundled checks for paper-wiki structure, Stacks source lookup fixtures and experiment records on Linux and Windows. You can inspect the commands and the results for a particular revision. [Workflow definition](../.github/workflows/checks.yml) · [GitHub Actions runs](https://github.com/vangarrel/MyMathsInstitute/actions/workflows/checks.yml)

## What was tried for the first public edition

On 3 December 2026, the Codex CLI loader (0.173.0-alpha.4.1) found all 18 project skills. Its plugin reader listed all seven skills in the local EGM runtime, including the five named by the template. The other two maths workflows are opt-in resources.

A fresh AI reader derived the exponent count and independently enumerated the plane map over the field with three elements. The pilot README disclosed the final numerical coefficient. The published exercise defines the period explicitly and leaves the numerical answer behind the solution link. A second fresh AI reader received only the proposed cycle argument and its reviewer instructions. It identified the degree-zero-divisor step and gave an elliptic-curve counterexample with a point of infinite order.

Local tests exercised the six SageMath rational-map cases (SageMath 10.7), the Lean audit and Proof Council suites with a real Lake binary (Lean 4.35.0), and the deterministic Discovery Proofs programme. The plane-period TeX example compiled, and the optional vocabulary manifest passed strict validation and produced a PDF. The optional MathWorld training workflow requires a separately supplied engine. Training and a full multi-round research campaign were outside these tests.

## Reproduce a mathematical or host-specific check

| What you want to check | How to do it |
| --- | --- |
| Skill discovery | Open a fresh local project chat and request the project path to `compare-enumerative-series/SKILL.md`. Compare it with the [instructions](getting-started.md#open-the-files). |
| A calculation beyond the period example | Try the plane-map question in the [walkthrough](getting-started.md#choose-a-problem-small-enough-to-steer). Over the field with three elements its image has seven points. The proof must still account for every field in the question. |
| SageMath helper | With Sage installed, run `sage -python .agents/skills/verify-rational-map-lifts/scripts/test_projective_map_checks.py`. It exercises rational and extension-field targets, dependent forms and nonreduced fibres. |
| Lean evidence | The [Lean audit helper and tests](../.agents/skills/discover-prove-math/scripts/test_lean_audit.py) explain how to give the tests a direct Lake binary. For a manuscript, retain the actual declaration, its assumptions and the correspondence with the assertion in the paper. |
| Independent proof reading | Try the [cycle comparison exercise](../examples/cycle-review/README.md). Give a fresh reader the proposed argument alone and compare its objection with the recorded verdict. |
