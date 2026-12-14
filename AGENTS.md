# Working with this collection

Use the researcher's current request to decide whether to start a research programme, read a reference, or work on the collection itself. The reusable prompt lives in `prompts/agentic-maths-research-template.md`. A project brief records which of its defaults the researcher has chosen.

Look up a maths skill in `.agents/skills/<name>/SKILL.md`. Resolve its supporting references and scripts relative to that directory. Two optional experimental workflows live in `optional-skills/`.

For a new research task, clarify the aim and use `labyrinth-exploration`, then `moonshot-math-research`, then `discover-hidden-math-structure`. Try competing approaches, record failed and neutral tests with their evidence, and explain what warrants sustained work. Reuse the existing comparison when resuming. Follow the [steering guide](.agents/skills/discover-prove-math/references/steering.md) for team updates and consequential decisions. Preserve independent readings and require radical honesty in subsequent discussion. A single calculation, review or edit keeps its stated scope.

The template uses names such as `egm:egm-review-loop`. If the EGM plugin is installed, use the relevant skill from it. Otherwise the corresponding text is in `third_party/egm/skills/egm-review-loop/SKILL.md`, with agent descriptions and standards under the same plugin root. Apply the mathematical review criteria in the research brief. An independent reading requires a reader with fresh context and access to the agreed materials.
