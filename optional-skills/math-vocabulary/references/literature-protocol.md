# Literature protocol: find, triage, save, extract

The goal is not a survey. It is to recover the *working vocabulary* of the
people who compute with these objects: the quantities they tabulate, the
functions in their closed forms, the identities they lean on. Everything
below serves that, so read papers with the extraction checklist open and stop
when the vocabulary stops growing.

## 1. Sources and how to reach them

Reachability differs by runtime; `scripts/probe_runtime.py` tells you which
mode you are in. Never work around a refusal (robots.txt, 403, 429) with a
different fetching mechanism — record the gap in `MISSING_PDFS.md` and carry
on with what is reachable.

| source | network mode (shell can reach the site) | fetch-tool mode (WebSearch/WebFetch only) |
|---|---|---|
| arXiv discovery | API: `http://export.arxiv.org/api/query?search_query=all:%22reflexive+polytope%22+AND+all:period&max_results=50` (Atom XML; ≤1 request / 3 s) | `WebSearch` with `allowed_domains: ["arxiv.org"]`; harvest ids from result URLs (`/abs/`, `/pdf/`, `/html/`) |
| arXiv metadata | same API by `id_list=` | `WebFetch https://arxiv.org/abs/<id>` — title, authors, date, abstract, comments, MSC/subjects |
| arXiv full text | `curl -L -A "math-vocabulary/1.0 (mailto:<user>)" https://arxiv.org/pdf/<id> -o paper.pdf`, then `pdftotext -layout` | `WebFetch https://arxiv.org/pdf/<id>` with a *targeted* prompt (see §5); several prompts per paper are normal; `arxiv.org/html/<id>` when available is easier to read |
| arXiv listing/search UI | `https://arxiv.org/a/<author>_<initial>_1` author pages work | refused by robots — use WebSearch instead |
| OEIS | `https://oeis.org/search?q=1,0,2,0,6,0,20&fmt=json` (JSON; also `q=id:A000984`) | search page refused; find A-numbers with `WebSearch "site:oeis.org <terms or sequence>"`, then `WebFetch https://oeis.org/A000984` (name, terms, FORMULA, COMMENTS lines) |
| Hugging Face papers (optional) | — | `hf_fs` `search hf://papers <query>` when the MCP is present; useful for ML-adjacent work, thin for pure mathematics |
| Semantic Scholar, zbMATH | only with an API key / when reachable | not used by default (rate-limited without a key) |
| MathOverflow, nLab, lecture notes | — | `WebSearch` without domain filter, for *names and conventions* only; never as the source of a numeric fact |

Politeness in network mode: one request every 3 seconds to arXiv, a real
User-Agent with a contact address, no parallel downloads, cache everything
under `literature/<id>/` so nothing is fetched twice.

## 2. Query families (run them all)

Build queries from `problem_frame.md`, not from memory. For each family write
2–4 queries and record them in `literature/queries.md` with the number of new
ids each produced, so the search is reproducible and its stopping point
visible.

1. **Objects × quantities.** Every object noun ("Laurent polynomial",
   "reflexive polytope", "Newton polytope") crossed with every quantity noun
   ("period integral", "Lefschetz thimble", "log term", "asymptotic
   expansion").
2. **Named theorems, conjectures and constructions** mentioned or implied by
   the statement (e.g. "Gamma conjecture", "Picard–Fuchs", "Batyrev mirror").
3. **Adjacent formulations** — the same integral under another name. Keep a
   synonym table in the frame and grow it as papers reveal aliases
   ("classical period" = "constant term series" = "period sequence";
   "Mahler measure" for `∫ log|f|`; "regularized quantum period").
4. **Example instances.** The closed forms the statement (or your own
   verified computation) gives for small cases: search the formula's
   fingerprint ("arccosh(1/(2t))", "complete elliptic integral" "reflexive
   polygon", "central binomial" "constant term").
5. **Authors** named in the statement or dominating family 1, via
   WebSearch `"<surname>" site:arxiv.org <topic>`.
6. **Integer sequences** that the problem generates (constant terms,
   lattice-point counts, coefficient sequences): OEIS by terms; a hit's
   FORMULA lines are operator suggestions (binomial, factorial, harmonic
   numbers, hypergeometric terms) and its COMMENTS often name the papers.
7. **Computational tools.** Papers or software that *compute* the
   quantities (Ehrhart/normal-form software for polytopes, GKZ/holonomic
   solvers, PSLQ/LLL constant recognition). They decide what is
   precomputable and at what cost.

A search that only runs family 1 finds the obvious papers and misses the
operators; families 3, 4 and 6 are where `binomial`, `ellipk`, `zeta(3)`
come from.

## 3. Triage rubric

Score each candidate 0–2 on five axes from its abstract (and, if cheap, its
introduction):

| axis | 2 | 1 | 0 |
|---|---|---|---|
| objects | exactly the statement's objects (same generality or a sub-case) | related objects (a generalisation, a mirror-side object) | unrelated |
| quantities | defines/computes the same integrals or coefficients | a transform or special case of them | none |
| gives a computable invariant or closed form | yes, with a recipe or table | mentions one | no |
| gives an identity/theorem in the problem's quantities | yes | conjectural or partial | no |
| authority | standard reference, or by the statement's authors | cited by such | unknown |

Tier: **core** ≥ 7 with objects ≥ 1 and quantities ≥ 1; **adjacent** 4–6;
**background** ≤ 3 but cited by ≥ 2 core papers; otherwise drop. Record the
scores in `papers.json` (`triage` field) — they justify the tiers in the
report and make a re-run comparable.

## 4. Citation chasing and stopping

For each core paper, fetch its reference list once (network: from the PDF
text; fetch-tool: `WebFetch` the PDF with "list the references whose titles
mention <object/quantity nouns>") and push matching titles back into the
candidate pool. Two rounds is usually enough.

Stop when (a) the last two query families produced < 30 % new ids, and (b)
the core tier has 8–15 papers, and (c) the last three core papers added no
new candidate vocabulary. Budget roughly 40–60 fetches in fetch-tool mode; if
the pool is still growing at that point, narrow the frame rather than
continuing.

## 5. Reading a paper for vocabulary (the extraction checklist)

Read core papers fully (text file, or 3–5 targeted WebFetch prompts on the
PDF), adjacent papers by abstract + definitions section. Write
`literature/<id>/notes.md` with these headings, leaving a heading empty
rather than omitting it:

- **Objects & setting** — how the paper's objects map onto the statement's
  (same normalisation? extra assumptions such as reflexivity, Fano,
  smoothness?).
- **Quantities** — each named quantity with the paper's notation, its
  definition, and *how it is computed* (exact combinatorics, a recurrence, a
  numerical integral, a table). This is the column supply.
- **Special functions & closed forms** — every named function appearing in a
  formula for the quantities (log, Gamma, polygamma, zeta values, complete
  elliptic integrals, hypergeometric, Bessel, arccosh, binomials/factorials/
  harmonic numbers…). This is the operator supply.
- **Integer sequences** — any explicit sequence, with OEIS numbers if given.
- **Identities & theorems** — relations among the quantities, with their
  hypotheses. Candidates for recovery targets and prover premises.
- **Conventions** — normalisations (factors of 2πi, sign of log t, which
  cycle) that differ from the statement or from other papers.
- **Known instances** — cases with exact values (validation data).
- **Vocabulary contributed** — the one-line list that will be merged in
  step 3 of SKILL.md, each entry tagged column / operator / predicate /
  constant / target / premise.

Useful WebFetch prompts for a PDF: "Give the definitions (verbatim, with
notation) of every quantity defined in sections 1–2"; "List every theorem or
proposition statement that relates <quantity A> to <quantity B>, verbatim";
"List every special function and every explicit closed-form formula in the
paper"; "Give the table of examples with their numeric or exact values".
Ask for verbatim text; summaries lose the normalisations.

## 6. Saving: `papers.json`, `index.md`, per-paper folders

`scripts/lit_index.py` owns the files; do not hand-edit `papers.json`.

```
literature/
├── queries.md            # family, query, date, new ids found (hand-written)
├── papers.json           # list of records, schema below
├── index.md              # rendered from papers.json
├── MISSING_PDFS.md       # rendered: papers without paper.pdf/paper.txt, with links
└── <arxiv-id>/
    ├── meta.json         # title, authors, date, abstract, categories, url
    ├── notes.md          # the extraction (§5)
    ├── paper.pdf         # network mode only
    └── paper.txt         # pdftotext output, or pasted text obtained by fetch
```

Record schema (`papers.json` entries):

```json
{"id": "1212.1722", "source": "arxiv", "title": "...", "authors": ["..."],
 "year": 2012, "url": "https://arxiv.org/abs/1212.1722",
 "tier": "core", "triage": {"objects": 2, "quantities": 2, "invariant": 2, "identity": 2, "authority": 2},
 "why": "one sentence", "vocabulary": ["column:c0k", "operator:binomial"],
 "found_by": ["family1:q3", "citation:1101.4512"], "has_pdf": false, "has_text": true}
```

OEIS entries use `"source": "oeis"`, `"id": "A000984"`. Problem-statement
facts (the tex file, the user's verified computations) are cited as
`"source": "statement"` so the proposal can say where every item came from.

## 7. What not to do

- Do not let one survey define the vocabulary; surveys compress exactly the
  conventions you need.
- Do not treat a formula found in a MathOverflow answer or lecture notes as a
  fact; use such sources to learn *names*, then find the paper.
- Do not download or store anything behind a paywall; arXiv versions only.
- Do not fabricate a reference: an item whose only source is your own
  recollection is tagged `sources: [recall]` and tiered `speculative` until a
  paper backs it.
