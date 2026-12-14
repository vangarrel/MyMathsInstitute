# My Maths Institute

Michel van Garrel assembled this collection of skills and prompts for mathematicians working with an AI assistant. The examples come from algebraic geometry, enumerative geometry and mirror symmetry.

A **skill** is a guide to a particular task, such as comparing two periods or checking a gluing formula. The **prompts** help you decide what would settle your question, steer the investigation and keep a record of what worked.

[Install the skills](#install-the-skills) · [Set up a project](#set-up-every-research-project) · [Try one calculation](#try-one-calculation) · [Browse the skills](docs/skills.md)

## Install the skills

Point your agentic harness (Codex, Claude Code or Antigravity) to [this repository](https://github.com/vangarrel/MyMathsInstitute). Ask it to download and install the skills **one by one** and tailor them to your research. Open your project folder and paste this request into a chat.

```text
Use https://github.com/vangarrel/MyMathsInstitute to set up this project.
Read docs/skills.md and ask me about my research, notation and preferred sources.

Download and install the skills I need one by one from .agents/skills/.
Keep each skill's full folder, including its references and scripts.
Check for links to other skills and tell me if any are missing.
Adapt the local copies to my conventions. Preserve existing customisations.
Show me where you installed each skill and check that its files open.

Copy the three Markdown files from prompts/ into this project's prompts/
folder. Use research-brief.md to help me write GOAL.md in the project root.
Keep any existing project files intact.
```

For example, if you work with curve counts, tell the assistant which grading you use and whether you want equality for each curve class or only after summing by degree. Point it to a paper whose conventions you follow.

**Check the installation.** In a fresh chat, ask “Which copy of Labyrinth would you use in this project? Show me its file path and explain its first step.” Substitute any skill you installed.

For manual setup, [download and extract the ZIP](https://github.com/vangarrel/MyMathsInstitute/archive/refs/heads/main.zip) or [clone the repository](docs/getting-started.md#open-the-files). Open the folder containing this README. Keep the skill folders together so their cross-references work.

## Set up every research project

Download all three files from [`prompts/`](https://github.com/vangarrel/MyMathsInstitute/tree/main/prompts) and keep a copy of that folder in **every research project**, even when the skills are already installed.

| File | How to use it |
| --- | --- |
| [Agentic maths research template](prompts/agentic-maths-research-template.md) | Choose the scope, resources and deliverables. For a full session, review the defaults and paste the part below the horizontal rule into your chat. |
| [Research brief](prompts/research-brief.md) | Copy it to `GOAL.md` in the project root. Fill in your question, assumptions, sources and what would count as an answer. |
| [Steering guide](prompts/steering.md) | Decide when you want updates, which decisions to keep and how to handle disagreements or changes of direction. |

For a short first session, fill in `GOAL.md` and try this request.

> Read GOAL.md and prompts/steering.md. Tell me what you think I want to understand and ask about any ambiguity that changes the mathematics. Work solo for this first round. Try different approaches and show me the most informative failure or success before committing to a long proof.

For a new research task, the assistant uses three skills in order after the opening interview.

1. [Labyrinth](.agents/skills/labyrinth-exploration/SKILL.md) maps the argument, earlier failures and the first missing implication.
2. [Moonshot](.agents/skills/moonshot-math-research/SKILL.md) tries different approaches on small cases where their predictions can disagree.
3. [Discover hidden mathematical structure](.agents/skills/discover-hidden-math-structure/SKILL.md) looks for the reason behind a revealing example and tests that explanation on another case.

The [research walkthrough](docs/getting-started.md) shows how to choose a first question, [resume a session](docs/getting-started.md#keep-a-record-you-can-return-to) or [work with an existing manuscript](docs/getting-started.md#use-the-collection-with-an-existing-manuscript).

To give a project its own GitHub repository, select **Use this template → Create a new repository** on the [repository page](https://github.com/vangarrel/MyMathsInstitute). Choose **Private** for an unpublished manuscript shared with invited collaborators.

## Try one calculation

To try a single skill, open the downloaded repository or attach the [series skill](.agents/skills/compare-enumerative-series/SKILL.md) to a chat. This example needs only pencil-and-paper algebra.

> Use the compare-enumerative-series skill. Work solo and answer in chat. Let W = x + y + 1/(xy), and let CT mean the coefficient of x⁰y⁰. Define the period of F to be the series whose coefficient of tᵐ is CT(Fᵐ). Find CT(Wᵐ) for every nonnegative integer m. If I add (xy)⁸ to W, what is the first coefficient of the period that changes, and by how much? Show me why.

Compare the reply with the [worked calculation](examples/plane-period/README.md). Look for the count of exponents that proves every earlier coefficient agrees. The example also explains the geometric input that identifies the original series with the regularised quantum period of the projective plane.

## Bring your own question

| If you are asking… | A place to begin |
| --- | --- |
| Which comparison would make these two mirror constructions agree? | [Map the missing implications](.agents/skills/labyrinth-exploration/SKILL.md) |
| Can these two proposed mechanisms be distinguished in a small example? | [Design a discriminating test](.agents/skills/moonshot-math-research/SKILL.md) |
| Which structure explains a pattern I found? | [Test the explanation on a new example](.agents/skills/discover-hidden-math-structure/SKILL.md) |
| Do these numbers come from the same virtual class? | [Audit the morphism and obstruction theories](.agents/skills/audit-virtual-class-comparisons/SKILL.md) |
| Which exceptional fibres survive a change of field? | [Check the rational map and the lift](.agents/skills/verify-rational-map-lifts/SKILL.md) |
| Does the cited theorem really supply this implication? | [Audit a Stacks Project citation](.agents/skills/stacks-proof-audit/SKILL.md) |

Browse the [complete skill catalogue](docs/skills.md) for discovery, formalisation, writing, seminars and independent review. The [checks](docs/checks.md) can be repeated from a fresh copy. Reuse terms and upstream credits are in the [licence](LICENSE) and [acknowledgements](THIRD_PARTY.md).

To try a fresh referee on a short proof, give them the [cycle comparison exercise](examples/cycle-review/README.md). Its verdict is folded away so you can attempt the argument first.
