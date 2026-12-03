# Literature Foundations For Autoresearch Loops

This note maps common research-agent and reproducibility ideas to the loop-goal design. Refresh sources during real research runs.

## Closed-Loop Research Agents

Karpathy-style autoresearch treats research as an agentic edit, run, compare, keep-or-discard loop. The transferable part is measurable iteration, not the ML domain.

Automated scientist systems show the value of separating idea generation, literature search, experiment execution, visualization, paper writing, and review. The skill maps these functions to subagent roles and trace folders.

Reflexion-style agent memory maps to loop traces, frontier summaries, and rejected-path memory. A loop should learn from prior failures without rewriting history.

Tree-search and jester roles map to explicit branching, evaluation, backtracking, and lateral exploration.

## Provenance And Reproducibility

W3C PROV separates entities, activities, and agents. The loop manifest records the same practical information: who or what acted, what was used, what was generated, and how it derives from prior loops.

FAIR principles support findable, accessible, interoperable, and reusable data, code, workflows, and metadata. The skill maps this to records, manifests, hashes, source logs, and HTML navigation.

RO-Crate style metadata supports portable research objects. The `make_loop_ro_crate.py` script writes a lightweight metadata record when a loop should be packaged.

Datasheets for datasets motivate dataset manifests that state source, motivation, composition, license, limitations, and intended use.

Open reproducible research practice requires data and code sufficient to rerun analysis. The loop therefore records commands, environment, inputs, outputs, metrics, and verification.

## Experimental Design

Sequential design, active learning, Bayesian optimization, and evolutionary search all choose the next experiment under budget. The skill uses a candidate queue scored by expected signal, cost, risk, and rejection gate.

Preregistration ideas map to the loop contract: before inspecting final evidence, state hypothesis, metric, denominator, analysis method, and full-run gate. Exploratory loops are allowed, but they must be labeled as exploratory and cannot be reported as confirmatory proof without new verification.
