# What pure mathematicians can borrow from X

## What X actually does

In Molly Graham's October 2026 interview, Astro Teller names five habits in order. Choose risks worth taking, change perspective, try an idea, judge the result dispassionately, and reinforce the habits that made the experiment possible. The fifth explains how the first four survive an uncomfortable result. Teller displays his own failures alongside colleagues' accounts. Graham describes a deliberately silly discussion about recyclable cars that led to a serious design question. Could a short-lived car be designed for easy recycling from the outset? Play changed the question people felt free to ask. [Graham and Teller, *Why you need to fail at work*](https://www.ted.com/podcasts/why-you-need-to-fail-at-work-with-astro-teller-transcript)

Teller's example of a six-month deadline starts with several rough prototypes. The team can combine what works in each. His monkey and pedestal illustrate which part to prototype first. Building the stand reveals nothing about whether the animal can recite Shakespeare. [Graham and Teller, *WorkLife*](https://www.ted.com/podcasts/why-you-need-to-fail-at-work-with-astro-teller-transcript) · [X on choosing the hardest test](https://x.company/blog/posts/the-monkey-the-tiger-beetle-and-the-language-of-innovation/)

X's selection criteria are a large human problem, a radical proposed solution and a technological development that makes it plausible. Its early investigations spend a little to learn about the largest uncertainty. X ties further investment to resolving a risk and agrees in advance on evidence that would justify shelving a project. [X's moonshot blueprint](https://x.company/blog/posts/moonshot-blueprint/) · [Teller's operating manual](https://x.company/blog/posts/a-peek-inside-the-moonshot-factory-operating-manual/)

Project Foghorn shows the value of specifying the question precisely. The team made methanol from seawater. Its cost analysis still gave the team grounds to close the project, and the team published its technical findings. The experiment answered a feasibility question. The decision to continue depended on an additional economic condition. [X's Foghorn project account](https://x.company/projects/foghorn/)

## What changes at the mathematician's desk

| Habit | How to use it in research |
| --- | --- |
| Choose the risk | Describe the gain in understanding. Which separate computations could follow from one construction? Give a mathematical reason to believe such a construction exists. |
| Change perspective | Allow a deliberately implausible question. If one forgets the marking, reverses the map or changes the equivalence relation, identify the assumption that suddenly becomes visible. Recover its strongest coherent formulation. |
| Try the idea | Keep rival mechanisms alive long enough to find a case on which they disagree. If symmetry makes them indistinguishable, look at the first asymmetric example. A small prerequisite is worth doing when it makes that example accessible. |
| Judge the result | State the claim the test could settle. A proof of an enabling lemma can justify a longer attempt. An example refuting a proposed comparison can redirect the work while the original conjecture stays open. |
| Reinforce the practice | Write down the most instructive failed prediction and who spotted it. Give a reusable obstruction a place beside the successful lemmas. After a surprise, take time to ask which definition now seems natural. |

The translation has a limit. A spending deadline can settle where to put the next month of work. Falsity requires a mathematical argument. Equally, a slow idea can earn time if it specifies a missing construction and explains what that construction would unlock. Thurston's account supplies a measure of the upside in terms of what mathematicians can now understand or communicate. Lakatos gives a way to use a counterexample by tracing it to the precise inference that failed. These are mathematical reasons for adopting the practices. X's accounts describe its experience. [Thurston, *On Proof and Progress in Mathematics*, §1](https://arxiv.org/abs/math/9404236) · [Lakatos, *Proofs and Refutations*, appendix 1](https://www.cambridge.org/core/books/abs/proofs-and-refutations/another-casestudy-in-the-method-of-proofs-and-refutations/AF9D68A35602B7F8F1409DF3E56C5D7B)

## What two tests can miss

Suppose two proposed equivariant classes agree after inverting $u$. Someone suggests that checking the fibre $u=0$ as well will recover the original equality. Make this precise as a claim about a $\mathbb Q[u]$-module $M$ and a difference $x\in M$. The rival explanation is that both tests can lose the same torsion.

- **Neutral.** A free module gives no choice between the predictions. Localisation is injective there. Computing many more free examples will not decide the question.
- **Failed.** Look for the shortest torsion chain with a nonzero multiple of $u$. In $M=\mathbb Q[u]/(u^2)$, the class $x=u$ is both divisible by $u$ and killed by $u$. This refutes the unrestricted deduction. It leaves the original geometric comparison open.
- **Promising.** Replace the special fibre by reduction modulo $u^r$. For $T$ the $u$-power torsion, test the prediction that exactly $u^rT$ remains undetected. In the example $r=2$ detects $x$. To apply this test geometrically, determine the exponent in the relevant module and establish the stronger congruence.
- **Fruitful result.** If $x=u^ry$ and $u^nx=0$, then $u^{n+r}y=0$. Conversely every element of $u^rT$ passes both vanishing tests. This proves the prediction for all modules and $r\geq1$. See [the original model calculation](../../labyrinth-exploration/examples/equivariant-pushforward/kernel.tex) and [the generalisation with Lean](../../formalize-lean-proof/references/section-zero.md#a-small-example).

A related exercise for mirror symmetry starts with the [wall coefficients](wall-coefficients.md). Ask what would allow a finite list of contact orders to determine the constant term. A nonzero polynomial invisible to all the sampled orders is an informative failure. It tells us to look for a geometric bound or a recurrence. It supplies neither.

## How the existing Codex maths skills fit

After Labyrinth has mapped the missing implications, use this skill to ask which change of viewpoint has earned a sustained proof attempt. Try small versions of the alternatives and record the evidence before choosing. The following handoffs depend on the work the researcher has requested.

| Mathematical situation | Skill and material to carry forward |
| --- | --- |
| An exact example exhibits a surprising cancellation | `discover-hidden-math-structure` takes the formula, conventions, competing explanations and the first test that separates them. It can also supply the initial example for a wider moonshot. |
| A conjecture or a substantial proof gap already has a research programme | `discover-prove-math` owns the target and its proof. Use `labyrinth-exploration`, then `moonshot-math-research`, then `discover-hidden-math-structure` at the start of a new task. Revisit them when the evidence changes. Return the best objection, exact surviving lemma and missing implication to the same record. |
| A decision needs a repeatable series of experiments | `loop-goal` can carry the domain, comparison, success criterion and stopping condition when an iterative experiment is in scope. A single decisive example can be recorded in a paragraph. |
| There is a manuscript, a source-dependent inference or a formal theorem to check | `evidence-backed-paper-review` checks the written claim against the argument. Use `stacks-proof-audit` for an applicable Stacks dependency or `formalize-lean-proof` for the specified Lean statement. Supply the exact claim and hypotheses. |
| A result or obstruction is ready to communicate | `write-rising-sea-mathematics` develops the mathematical exposition. `explain-mathematical-progress` identifies the gain over the previous understanding. `curate-math-research` preserves established results and retired routes when project curation is requested. |

The worked example follows a single inference from numerical evidence to a geometric proof obligation. [Wall coefficients and a closed invariant](wall-coefficients.md)
