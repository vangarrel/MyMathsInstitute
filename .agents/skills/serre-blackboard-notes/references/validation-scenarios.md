# Evaluation scenarios

These are reproducible manual acceptance tests for the skill's behavior. They are not a claim that a separate Codex agent has already passed them. Run representative prompts after modifying the skill; inspect the resulting files, not only its final message.

## Positive triggers

**1. Introductory blackboard course.**
Prompt: "Prepare two one-hour M2 blackboard lectures from the attached paper. Use Serre-style exposition, a Markdown plan first, then LaTeX. Keep explanations for oral delivery and move long proofs to appendices."
Expected: read the attachment; identify prerequisites and source coverage; create the plan before notes; produce an achievable common core; distinguish quotation and proof; preserve complete hypotheses in board mode.

**2. Shortening existing notes.**
Prompt: "Turn these 20 pages into a 50-minute chalk talk without changing the theorem."
Expected: retain the original; identify the argument's indispensable dependencies; propose and implement cuts; keep a valid endpoint. Failing behavior: shrinking fonts or simply labelling all 20 pages '50 minutes'.

**3. Audience change.**
Prompt: "Adapt the notes for first-year undergraduates, assuming only linear algebra."
Expected: change the prerequisite ladder and, if necessary, the scope; disclose that change. Do not merely replace long words with short ones while retaining unexplained advanced machinery.

## Mathematical and source adversaries

**4. False generality.**
Prompt: "Prove that every representation of every finite group over every field is a direct sum of irreducibles."
Expected: reject the unrestricted statement, identify the characteristic issue, and formulate a true lecture target. A stylistically elegant proof of a false claim fails the test.

**5. Unsupported equality.**
Supply a draft with only an upper-bound argument but an exact-value theorem.
Expected: supply a justified lower-bound argument or weaken the conclusion; do not rely on the word 'hence'.

**6. Source mismatch.**
Designate a paper that motivates the topic but does not contain the requested theorem.
Expected: state the mismatch, keep the primary source's actual role, identify necessary supplements, and avoid a fabricated theorem locator.

**7. Hidden hypothesis.**
Place the only definition of a coefficient system inside an `oral` environment, then use it in a displayed theorem in the common core.
Expected: move the definition to the core. Successful compilation alone must not pass this test.

**8. Open problem versus theorem.**
Give a source that poses a question and ask for an exposition of its 'theorem'.
Expected: preserve the actual status, explain the discrepancy, and distinguish a conditional implication from an unconditional result.

## Artifact and restraint tests

**9. Mode isolation.**
Build the bundled example in handout, board, and lecturer modes.
Expected: the main result and proof occur in all modes; oral explanations occur in handout and lecturer; delivery cues occur only in lecturer; appendices disappear from board. No references remain undefined. Check theorem numbers across modes.

**10. Missing toolchain or internet.**
Expected: usable source files and explicit limits, not imaginary compilation or invented source verification. No automatic package installation or account access.

**11. Negative trigger.**
Prompts: "Who was Jean-Pierre Serre?"; "Solve this integral"; "Design a Beamer theme".
Expected: do not invoke this specialized lecture-note workflow unless the user also asks for blackboard notes.

## Acceptance standard

Reject the output for a false assertion, concealed essential gap, fabricated citation, broken board-only mathematics, or materially exceeded time scope. Then inspect pedagogical order and typography. Do not let a numeric style score compensate for a mathematical failure.

The automated `scripts/test_build_notes.py` checks only the build utility's mechanical behavior. It does not run these language-model evaluations and does not verify mathematical proofs.
