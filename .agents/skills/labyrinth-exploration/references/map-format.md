# Keeping a research map

Start with the project's current record. A TeX label, the exact statement, its status, the indispensable inputs and a pointer to the proof are enough to resume many arguments. Put a counterexample next to the assertion it defeats. Keep a dated note when the scope or proof changes, and preserve credit for an idea or objection.

## An optional structured map

Use a single JSON file for a new map that needs navigable dependencies or an offline HTML view. If a project already maintains a claim register, generate a view from it when useful and keep its existing record authoritative. The geometry format below has its own schema. Existing upstream Labyrinth projects can continue using their own engine and records.

The top-level fields are `title`, `target` (the ID of the principal claim) and `claims`. A claim has a unique `id`, a short `title`, its precise `statement` and one of the four statuses in the skill. IDs start with a letter and can include digits, periods, underscores and hyphens. The other fields serve distinct purposes.

| Field | Meaning |
| --- | --- |
| `uses` | IDs of indispensable inputs to this particular argument. In a proved or conditional entry these are established claims. For a chain of conditionals, record the proved implication as an input and carry its undischarged hypotheses explicitly. |
| `assumes` | IDs of additional mathematical assumptions for the conditional derivation. Ordinary hypotheses already quantified in the theorem belong in its statement. If an assumption is later proved, check the application and revise the dependent claim. |
| `routes` | IDs of alternative approaches to this target. Giving up one route leaves the others available. |
| `tests` | IDs of claims tested by the current entry. A test can be informative while the tested claim stays unresolved. |
| `evidence` | A list of objects with `kind` and `detail` and an optional source `url`. The kinds are `argument`, `source`, `exact`, `sample`, `heuristic` and `counterexample`. Give a derivation or an exact locator, such as a TeX file and label, theorem and version, or script and inputs. Specify the finite domain certified by an exact computation. |
| `review` | Optional text. Include the review type, revision or artefact, verdict and coverage when known. Update it when the underlying proof changes. |
| `next`, `lesson` | The next discriminating step, or the precise lesson of a refutation. Give a lesson for each refuted assertion. |

An optional top-level `history` list holds dated changes as `{"date":"YYYY-MM-DD","claim":"claim-id","change":"What changed and why."}`. Use the existing project journal instead when it already records these changes. The [plane-period map](../examples/plane-period/map.json) closes a question by an all-degree argument. The [virtual-pushforward exercise](../examples/equivariant-pushforward/map.json) keeps the geometric target open and identifies the torsion group needed for one route.

## Commands

Set `skill_dir` to the directory of the loaded `SKILL.md`. The following commands read the project map at `research/map.json`.

```sh
python3 "$skill_dir/scripts/map.py" check research/map.json
python3 "$skill_dir/scripts/map.py" status research/map.json
python3 "$skill_dir/scripts/map.py" build research/map.json
```

`status` prints the target, its outstanding inputs, and the outstanding assumptions of each listed alternative. `build` writes `research/map.html`. It can refresh a view made by this tool. The resulting file can be read offline, and its claim links work in a browser. The helper uses the Python standard library. It checks record consistency, including dangling links, circular proof dependencies and unsupported status combinations. Assess the mathematical content of each piece of evidence separately.
