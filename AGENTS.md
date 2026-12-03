# Working with this collection

Use the researcher's current request to decide whether to start a research programme, read a reference, or work on the collection itself. The reusable prompt lives in `prompts/agentic-maths-research-template.md`. A project brief records which of its defaults the researcher has chosen.

Look up a maths skill in `.agents/skills/<name>/SKILL.md`. Resolve its supporting references and scripts relative to that directory. Two optional experimental workflows live in `optional-skills/`.

The template uses names such as `egm:egm-review-loop`. If the EGM plugin is installed, use the relevant skill from it. Otherwise the corresponding text is in `third_party/egm/skills/egm-review-loop/SKILL.md`, with agent descriptions and standards under the same plugin root. Apply the mathematical review criteria in the research brief. An independent reading requires a reader with fresh context and access to the agreed materials.
