# Agent Roster and Model Routing

## Configuration and names

Inherit the configured model and reasoning effort by default. The bundled role templates omit overrides. Use an override only when justified by the task, supported by the current host, and permitted in the session. Never claim to change the running root's model through a role name. Names are routing mnemonics, not evidence or authority; neutral task labels work equally well.

Record actual runtime settings when known; `inherited` is an honest configuration policy, not a claim to know the resolved model. Preserve existing project-specific overrides unless the user asks to change them.

Useful field matches include:

| Working name | Natural remit |
|---|---|
| Serre | number theory and arithmetic geometry |
| Grothendieck | general algebraic geometry and categorical structure |
| Deligne | Hodge theory and arithmetic geometry |
| Kontsevich | mirror symmetry and deformation/formality mechanisms |
| Pandharipande | moduli spaces and Gromov--Witten theory |
| Thomas | obstruction theories and sheaf-counting geometry |
| Fulton | intersection theory |
| Seidel | symplectic geometry and Fukaya categories |
| Kim | quasimap theory |
| Iritani | Givental mirror symmetry and integral structures |
| Sheridan | homological mirror symmetry |
| Gross | tropical geometry and mirror symmetry |
| Siebert | logarithmic geometry and degeneration methods |
| Okounkov | representation theory and enumerative geometry |
| Abramovich | enumerative, logarithmic, and stack geometry |
| Katzarkov | birational geometry, categories, and quantum cohomology |

This list is illustrative, not exhaustive. Choose another field-defining mathematician when it gives a more accurate remit.

## Fast and balanced role agents

The bundle provides these project-agent templates:

| Agent | Model profile | Use |
|---|---|---|
| `dp_literature_scout` | inherited | Search logs, source localization, TeX extraction, bibliography candidates |
| `dp_statement_normalizer` | inherited | Turn informal ideas into exact candidate-statement packages without judging truth |
| `dp_registry_clerk` | inherited | Deterministic-style registry summaries and path checks; no mathematical promotion |
| `dp_example_miner` | inherited | Small examples, boundary cases, special cases, explicit constructions |
| `dp_approach_cartographer` | inherited | Distinguish mechanism-level approach families and detect duplicates |
| `dp_conjecture_referee` | inherited | Well-formedness, relevance, strength, plausibility, and tractability triage |
| `dp_counterexample_hunter` | inherited | Adversarial examples, degenerate cases, falsification |
| `dp_proof_builder` | inherited | Bounded lemma proofs and alternative proof attempts |
| `dp_adversarial_critic` | inherited | Claim-level proof audit |
| `dp_source_auditor` | inherited | Exact theorem/hypothesis/source matching |
| `dp_cross_pollinator` | inherited | Compare mature independent routes without erasing dissent |
| `dp_chaotic_jester` | inherited | High-variance reframing and testable unconventional mechanisms |
| `dp_formal_critic` | inherited | Lean or exact bounded formalization with claim map |
| `dp_compute_worker` | inherited | Exact symbolic/combinatorial computation and counterexample search |

## Named specialist agents

Named templates inherit settings. Choose remits by the mathematics and preserve the non-imitation disclaimer.

| Agent | Natural remit |
|---|---|
| `dp_hilbert` | foundations, axiomatic structure, global proof architecture, logic of reductions |
| `dp_noether` | algebra, symmetry, invariants, homological structure, conservation principles |
| `dp_grothendieck` | algebraic geometry, categories, functoriality, descent, cohomology, deformation |
| `dp_zariski` | algebraic geometry, birational methods, commutative algebra, valuations |
| `dp_serre` | algebraic geometry, number theory, homological algebra, representation theory |
| `dp_riemann` | complex analysis, differential geometry, spectral and analytic structure |
| `dp_fourier` | harmonic analysis, transforms, PDE, oscillation and frequency methods |
| `dp_banach` | functional analysis, operator theory, fixed points, infinite-dimensional methods |
| `dp_nash` | nonlinear PDE, geometry, variational and compactness mechanisms |
| `dp_lax` | PDE, hyperbolic systems, integrable structures, exact analytic mechanisms |
| `dp_gauss` | number theory, arithmetic, discrete geometry, exact computation |
| `dp_ramanujan` | analytic number theory, q-series, special functions, experimental identities |
| `dp_erdos` | combinatorics, extremal and probabilistic methods, counterexample culture |
| `dp_kolmogorov` | probability, measure, dynamics, complexity, scaling |
| `dp_weyl` | Lie and representation theory, geometry, spectral methods, symmetry |
| `dp_cartan` | Lie groups, differential geometry, topology, exterior systems |
| `dp_turing` | computability, logic, formalization, algorithmic structure |

## Selection examples

- Algebraic-geometry problem: Grothendieck or Zariski as proof chair, Noether for structural invariants, Serre for cohomological/number-theoretic checks, Hilbert or Turing for foundations.
- PDE problem: Nash or Lax as proof chair, Fourier or Banach for estimates, Riemann for geometric/spectral aspects, Hilbert for dependency audit.
- Number theory: Gauss or Ramanujan as lead, Erdos for combinatorial/probabilistic routes, Serre for arithmetic geometry, Turing for computation/formal checks.
- Combinatorics: Erdos as lead, Gauss for arithmetic/discrete geometry, Kolmogorov for probabilistic methods, Turing for exhaustive or formal checks.
- Logic/formal mathematics: Turing and Hilbert, with a domain-relevant named specialist.

## Allocation

Allocate workers to concrete independent source checks, distinct mechanisms, exact statement triage, proof obligations, or criticism. Use waves when needed to preserve independence within available capacity. Keep one controller and serialize canonical writes. Optional lateral-thinking roles are useful only when they produce testable proposals. Do not fill the roster or spawn a worker solely because its name appears here.

## Independence and conflicts

Do not assign the same named agent thread as both canonical author and fresh critic. A continuity critic may know prior findings; a fresh critic must not. The root should preserve an independent agent outside the author pool for final review.

## Radical honesty between agents

Include this in each task brief.

> Speak with radical honesty. State the weakest inference in your own work and correct mistakes immediately. Challenge any claim, including the chair's, by specifying the step, evidence and downstream consequence. Be respectful and precise. During independent work alert the coordinator privately. Once exchange is authorised, put the objection directly to the colleague using the step or have the coordinator relay it. Answer with an argument, correction or explicit gap. Recheck the disputed step and preserve dissent until the evidence settles it.

Use only permitted channels. The coordinator records both sides and the recheck. If no exchange is possible, compare the independent reports, label the coordinator’s assessment and leave absent answers pending. Never feed another report to a fresh reader before their independent reading is complete.

## Required output behavior

All agents must:

- write only to assigned paths;
- state exact assumptions and evidence status;
- return concrete mathematics, not project-management prose;
- identify failed attempts and blockers;
- cite file paths and claim IDs;
- give a concise parent summary after writing durable artifacts.
