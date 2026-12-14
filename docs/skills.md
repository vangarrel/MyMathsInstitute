# Which skill fits my question?

Each link opens the actual instructions. Start with the task that is blocking the mathematics. For a new research task, use the first three skills below in order after the opening interview. Take the map from Labyrinth into Moonshot, then use Discover hidden mathematical structure to explain and test what you found. A single calculation or manuscript question can use one skill on its own.

## Find a mechanism or construct a proof

| Skill | What to give it | What to look for |
| --- | --- | --- |
| [Labyrinth exploration](../.agents/skills/labyrinth-exploration/SKILL.md) | The target and the arguments tried so far | A map of which implications remain open and which routes share an obstruction. |
| [Moonshot maths research](../.agents/skills/moonshot-math-research/SKILL.md) | Competing explanations for a phenomenon | A small case where the explanations predict different outcomes. |
| [Discover hidden mathematical structure](../.agents/skills/discover-hidden-math-structure/SKILL.md) | An unexpected example or a table you can reproduce | An explanation, a test on a different case and the precise gap that remains. |
| [Discover and prove mathematics](../.agents/skills/discover-prove-math/SKILL.md) | A precise lemma, the permitted inputs and the failed arguments | A proof, counterexample, conditional statement or identified gap. The template leaves a dedicated campaign for the researcher to start or delegate. |
| [Loop goal](../.agents/skills/loop-goal/SKILL.md) | A repeatable test with an explicit stopping condition | A record of the trials and the evidence for each outcome. |

## Check a geometric comparison

| Skill | A typical question |
| --- | --- |
| [Compare enumerative series](../.agents/skills/compare-enumerative-series/SKILL.md) | Which grading, completion or coordinate makes this period comparable to the generating series? What gives an all-degree identity? |
| [Audit virtual-class comparisons](../.agents/skills/audit-virtual-class-comparisons/SKILL.md) | Which morphism pushes forward this class? Are the obstruction theories compatible on its actual image? |
| [Verify rational-map lifts](../.agents/skills/verify-rational-map-lifts/SKILL.md) | What is the source open of this plane map, and what can its finite-field image tell us about the lift? |
| [Stacks proof audit](../.agents/skills/stacks-proof-audit/SKILL.md) | Does the cited tag have the needed hypotheses and conclusion at this line? |
| [Formalise a Lean proof](../.agents/skills/formalize-lean-proof/SKILL.md) | What is the full type of the compiled declaration? Which geometric input is still assumed? |

## Read, write and explain

| Skill | What it produces |
| --- | --- |
| [Maths paper wiki](../.agents/skills/maths-paper-wiki/SKILL.md) | A reading companion that ties definitions and citations to the proof steps using them. |
| [Evidence-backed paper review](../.agents/skills/evidence-backed-paper-review/SKILL.md) | A claim-by-claim reading of the supplied manuscript and the evidence behind it. |
| [Write rising-sea mathematics](../.agents/skills/write-rising-sea-mathematics/SKILL.md) | A readable proof with precise references, complete new arguments and a [Section 0 and Lean companion](../.agents/skills/formalize-lean-proof/references/section-zero.md) for research articles. |
| [Explain mathematical progress](../.agents/skills/explain-mathematical-progress/SKILL.md) | An account of the prior obstacle, the decisive idea and what becomes possible. |
| [Curate maths research](../.agents/skills/curate-math-research/SKILL.md) | An index that points to the current proof, its status and earlier attempts. |
| [Serre-style blackboard notes](../.agents/skills/serre-blackboard-notes/SKILL.md) | A timed outline and board-ready TeX for a research seminar or graduate lecture. |

## Longer proof programmes and computational experiments

The first two workflows below are additional project skills with explicit invocation. Use them when you have chosen the corresponding research programme.

| Skill | When to use it |
| --- | --- |
| [Discovery Proofs](../.agents/skills/discovery-proofs/SKILL.md) | You want several independent approaches, with each precise statement and reviewed proof kept on file. Invoke `$discovery-proofs`. |
| [Proof Council](../.agents/skills/proof-council/SKILL.md) | You want authors and critics working on a specified statement with a frozen proof and a fresh referee. Invoke `$proof-council`. |
| [Math vocabulary](../optional-skills/math-vocabulary/SKILL.md) | You want to choose the quantities and operators a symbolic conjecture search can use. Its manifest tools use PyYAML. |
| [MathWorld discovery](../optional-skills/mathworld-discovery/SKILL.md) | You already have access to the compatible `mathworld-rl` engine and want to design a data set, domain verifier and experiment. |

The last two are optional workflows. Read them by path or copy both folders from `optional-skills/` into your own project's `.agents/skills/`. The MathWorld engine is distributed separately. You can use the rest of this collection without it.

## The Elephant–Goldfish skills in the prompt

Google's EGM project supplies the review method. In a host with its plugin installed, the template uses the qualified names below. Without plugin registration, the links open the bundled skill texts. The same directory contains the reviewers and document standards that the skills refer to. Actual independent review requires a separate reader.

| Template name | Role in a research project |
| --- | --- |
| [`egm:egm-brainstorm`](../third_party/egm/skills/egm-brainstorm/SKILL.md) | Elicit the question, alternatives and success criteria. |
| [`egm:egm-draft`](../third_party/egm/skills/egm-draft/SKILL.md) | Develop and review the brief section by section. |
| [`egm:egm-review-loop`](../third_party/egm/skills/egm-review-loop/SKILL.md) | Give a fresh reader a frozen proof and the mathematical standard in the brief. |
| [`egm:egm-resolve`](../third_party/egm/skills/egm-resolve/SKILL.md) | Record an objection, its effect and the evidence for a repair. |
| [`egm:egm-review`](../third_party/egm/skills/egm-review/SKILL.md) | Upstream's review for software specifications. The template directs mathematical reviews to the configurable review loop. |

The bundled runtime also contains upstream's bootstrap and drift-report tools for software documentation. To install this exact copy as a native plugin in Codex CLI, run the following from the repository root, then start a new session.

```sh
codex plugin marketplace add .
codex plugin add egm@my-maths-institute
```

The [project marketplace](../.agents/plugins/marketplace.json) points to the bundled directory. Google's [Codex guide](https://github.com/google/elephant-goldfish-model/blob/dea7761de06ce5b51c177ebb9bba0469f24af5a4/docs/codex.md) gives the desktop installation route and describes what isolation depends on.
