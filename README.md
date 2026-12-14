# My Maths Institute

A prompt and a collection of research skills assembled by Michel van Garrel for mathematicians working with an AI assistant. The emphasis is on algebraic geometry, enumerative geometry and mirror symmetry.

The **prompt** is a research brief you can change. A **skill** is a short guide to one mathematical task. You might ask the assistant to compare two periods in the same coordinate, check a gluing argument against its obstruction theories, or find the first lemma missing from a proof. You supply the question and decide what would settle it.

## Try one calculation

1. [Download the repository as a ZIP](https://github.com/vangarrel/MyMathsInstitute/archive/refs/heads/main.zip) and extract it. In your favourite agentic harness (Codex, Claude Code, Antigravity), open the extracted folder containing this README as a local project. If you already use Git, you can clone the repository instead.
2. Start a chat in that folder and paste the following request. It needs only pencil-and-paper algebra.

   > Use the project copy of the compare-enumerative-series skill. Work solo and answer in chat. Let W = x + y + 1/(xy), and let CT mean the coefficient of x⁰y⁰. Define the period of F to be the series whose coefficient of tᵐ is CT(Fᵐ). Find CT(Wᵐ) for every nonnegative integer m. If I add (xy)⁸ to W, what is the first coefficient of the period that changes, and by how much? Show me why.

3. Compare the reply with the [worked calculation](examples/plane-period/README.md). Look for the count of exponents that proves every earlier coefficient agrees. The example also explains the geometric input that identifies the original series with the regularised quantum period of the projective plane.

Using a chat with file uploads? Attach the [series skill](.agents/skills/compare-enumerative-series/SKILL.md) and paste the same request. For this calculation the question and the skill fit in one chat.

## Bring your own question

Start with the [research walkthrough](docs/getting-started.md). It shows how to fill in the [full prompt](prompts/agentic-maths-research-template.md), choose the size of the first round, and resume a project. There is also a [short brief](prompts/research-brief.md) you can copy into your manuscript folder.

For a new research task, the assistant first asks what would count as an answer. It then uses three skills in order.

1. [Labyrinth](.agents/skills/labyrinth-exploration/SKILL.md) maps the argument, earlier failures and the first missing implication.
2. [Moonshot](.agents/skills/moonshot-math-research/SKILL.md) tries different approaches on small cases where their predictions can disagree.
3. [Discover hidden mathematical structure](.agents/skills/discover-hidden-math-structure/SKILL.md) looks for the reason behind a revealing example and tests that explanation on another case.

Before committing to a long proof, the assistant reports what failed, what survived and which lemma is now worth proving. The [steering guide](.agents/skills/discover-prove-math/references/steering.md) shows how to follow teams and intervene when the direction changes. For a single calculation or a focused review, you can go straight to the relevant skill.

To give a project its own GitHub repository, select **Use this template → Create a new repository** on the [My Maths Institute repository page](https://github.com/vangarrel/MyMathsInstitute). Choose **Private** if you want to work on an unpublished manuscript with invited collaborators.

| If you are asking… | A place to begin |
| --- | --- |
| Which comparison would make these two mirror constructions agree? | [Map the missing implications](.agents/skills/labyrinth-exploration/SKILL.md) |
| Can these two proposed mechanisms be distinguished in a small example? | [Design a discriminating test](.agents/skills/moonshot-math-research/SKILL.md) |
| Do these numbers come from the same virtual class? | [Audit the morphism and obstruction theories](.agents/skills/audit-virtual-class-comparisons/SKILL.md) |
| Which exceptional fibres survive a change of field? | [Check the rational map and the lift](.agents/skills/verify-rational-map-lifts/SKILL.md) |
| Does the cited theorem really supply this implication? | [Audit a Stacks Project citation](.agents/skills/stacks-proof-audit/SKILL.md) |

Browse the [complete skill catalogue](docs/skills.md) for discovery, formalisation, writing, seminars and independent review. The [checks](docs/checks.md) can be repeated from a fresh copy. Reuse terms and upstream credits are in the [licence](LICENSE) and [acknowledgements](THIRD_PARTY.md).

To try a fresh referee on a short proof, give them the [cycle comparison exercise](examples/cycle-review/README.md). Its verdict is folded away so you can attempt the argument first.
