# From a question to a first research session

## Open the files

For guided installation, [give your assistant the setup request](../README.md#install-the-skills). For each research project, copy the [research template](../prompts/agentic-maths-research-template.md), [brief](../prompts/research-brief.md) and [steering guide](../prompts/steering.md) into its `prompts/` folder. Preserve any changes you have already made.

For manual setup, download and extract the [ZIP](https://github.com/vangarrel/MyMathsInstitute/archive/refs/heads/main.zip). Open the folder containing `README.md`, `prompts` and `examples` as a local project in your assistant. For a Git checkout the equivalent commands are

```sh
git clone https://github.com/vangarrel/MyMathsInstitute.git
cd MyMathsInstitute
```

For a project that you and collaborators will keep on GitHub, open the [public template](https://github.com/vangarrel/MyMathsInstitute), select **Use this template → Create a new repository**, and choose an owner, name and visibility. Clone or download your new repository and open its folder in the same way. [GitHub's guide to starting from a template](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template)

Codex reads project skills in `.agents/skills`. To check discovery, open a fresh chat in this folder and ask it to locate the project copy of `$compare-enumerative-series`. Its path should end in `.agents/skills/compare-enumerative-series/SKILL.md`. You can also ask it to read that file by path. The dot at the start of `.agents` can make the folder invisible in a file browser. [Codex skills guide](https://developers.openai.com/codex/skills/)

In another assistant with local file access, give it the path of the skill you want. In a chat with uploads, attach the prompt, the selected `SKILL.md`, any supporting pages needed for that question, and the mathematical sources you intend to share. A text-only conversation can work through the mathematics. Running a script or inspecting a local manuscript requires access to that file and the appropriate tool.

## Choose a problem small enough to steer

For a first session, try the question on the [front page](../README.md#try-one-calculation). For your own work, make a local copy of the [short brief](../prompts/research-brief.md) as `GOAL.md` and give the assistant one statement, its hypotheses and a test that could change your mind. For instance,

> Over a field k, consider the rational map from the projective plane given by [yz : zx : xy]. Determine the image on k-points of its domain of definition. Account for the coordinate lines. This round is settled by an argument valid over every field. Work solo and write the proof in chat.

For an enumerative problem, a brief might read

> My draft compares the contribution of a decorated tropical type with a coefficient in the logarithm of a wall function. Read the definitions and the proposed comparison in the attached draft. Write the required equality, name its two sides and trace the first unsupported implication. A precise obstruction is a sufficient result for this round.

## Use the full prompt

Open the [research template](../prompts/agentic-maths-research-template.md). Copy the part **below the horizontal rule** into a new chat. Fill in its research-brief table, or point that table to your completed `GOAL.md`. Give precise paths or attach the authoritative sources. Review the settings before sending the prompt.

| Setting | A useful first choice | When to change it |
| --- | --- | --- |
| Deliverable | One proof or obstruction in chat | Ask for a TeX article and compiled PDF when you want a manuscript. |
| Agents and resources | Solo, one fifteen-minute round, hand calculations | For independent approaches, choose a team limit and a round cap. A fresh review needs an agent or human reader who has yet to see the discussion. |
| Section 0 and Lean | Omit Lean and heavy jobs for this chat calculation | For a TeX research note or article, the template asks for all conjectural inputs in Section 0 and a Lean proof of the remaining deductions. Supply the pinned environment and record any gaps in coverage. |
| Git and sharing | Local edits in the named project | Specify the destination and branch when you want to share or push work. |

The template gives `prove/scripts/slot.py` as an example of a machine-specific resource wrapper. Supply the actual command used on your machine if you have one. With the first-session settings above, every step can be done by hand.

## The first investigation

Start with a short interview. If the statement is already clear, the assistant can state its understanding and take the first agreed step. For a new research question, use the following sequence even if you have a favourite strategy.

1. **[Labyrinth](../.agents/skills/labyrinth-exploration/SKILL.md)** identifies what the proof needs. For the plane map above, distinguish the image on the open torus from the image of points on the coordinate lines.
2. **[Moonshot](../.agents/skills/moonshot-math-research/SKILL.md)** tries different approaches. Can one construct a preimage by applying the displayed formula again? Can the pattern of zero coordinates exclude some target points? Try both tests before generalising.
3. **[Discover hidden mathematical structure](../.agents/skills/discover-hidden-math-structure/SKILL.md)** asks what explains the calculation. On the torus the map takes coordinatewise reciprocals, up to projective scale. Predict what applying it twice does and check this directly. Now try a point with exactly one zero coordinate. Which step fails?

Ask for the evidence behind each proposed route. The [record of attempts](../.agents/skills/discover-prove-math/references/research-loop.md#record-of-approaches) distinguishes failed, promising, neutral and fruitful tests. A proposed test stays untried until someone carries it out.

If you use teams, the [coordinator](../prompts/steering.md#teams-and-milestones) tells you who has started, what each team is testing and what changed at a milestone. Ask for the alternatives before committing to a major change. Preserve independent first readings. During shared work, [radical honesty](../.agents/skills/discover-prove-math/references/research-loop.md#radical-honesty-between-agents) means naming the exact inference in doubt, obtaining the author's response and checking it. A missing reply remains pending.

## Keep a record you can return to

The project chat, called the **Elephant** in the template, keeps track of hypotheses and decisions. A **Goldfish** is a fresh reader given the precise question, definitions and a frozen proof or brief. Ask that reader to identify the first implication they cannot justify. If your assistant has no independent readers, you can give the same packet to a colleague. Record who read which version and what they actually checked.

Put a short statement and its current status in your project record. For example, “The constant-term formula holds for all degrees by the exponent count. The comparison with the quantum period uses the cited toric formula.” When a proof breaks, save the line where it breaks and what would repair it. For a longer project the template supplies claim and approach ledgers.

At each use of an imported result, [record the source](../.agents/skills/maths-paper-wiki/references/source-records.md), the edition checked, the section and result label, and why its hypotheses hold. Update the wiki of a paper you use regularly. For a manuscript, the [writing guide](../.agents/skills/write-rising-sea-mathematics/references/article-voice.md), [author and critic procedure](../.agents/skills/discover-prove-math/references/author-critic.md) and [two worked TeX and Lean examples](../.agents/skills/formalize-lean-proof/references/section-zero.md) show how to present the argument and distinguish the proved deductions from their inputs.

To resume, open a chat in the same research folder and send

> Read GOAL.md, the latest checkpoint and the record of approaches tried. Restate our question, the strongest established result and the first open implication. Take the next step we agreed.

## Use the collection with an existing manuscript

You can keep the kit beside the manuscript and point the assistant to the relevant files in both folders, if it has access to both. For automatic Codex discovery in the manuscript's project, copy the individual folders inside `.agents/skills` to that project's `.agents/skills`. Preserve their names and their sibling layout so the cross-references resolve. If the project already has a skill with the same name, choose the version you intend to use. Keep its existing `AGENTS.md` and copy in any working conventions you want.

Copy `prompts/` and, for offline access to the EGM text and reviewer roles, `third_party/egm/`. Carry over the licences when redistributing a copy. The [catalogue](skills.md) links the five EGM skills used in the template and explains how to invoke them.
