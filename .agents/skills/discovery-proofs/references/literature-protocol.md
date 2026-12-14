# Literature and Source Protocol

## Anti-anchoring exposure plan

Each selected round proposal declares a literature baseline, blind teams, full-literature teams, and a mathematical release checkpoint. Blind teams receive authoritative definitions and the declared baseline but not the favored-source mechanism or route ranking. Source-informed teams may mine the full corpus but cannot inspect blind-team work before release. Literature and discovery therefore constrain each other without forcing every explorer into the first recognizable published method. After release, exchange exact source theorems as typed, hash-bound cross-pollination packets with hypotheses and direction visible.

## Purpose

Literature is used for definitions, known examples, exact theorems, proof methods, counterexamples, and scope checks. It is not a substitute for reading the theorem actually invoked.

## Search order

Prefer the corrected journal version when accessible and appropriate to the claim. A checked versioned arXiv paper, textbook edition, monograph or precise Stacks tag is also suitable. Respect a designated version. Record author-posted texts by their actual date or revision. Use summaries to locate primary passages. Compare labels, assumptions and conclusions before transferring references. Keep source records and recurring paper wikis current, including the exact sections and labelled clauses cited in the proof.

For current or niche claims, search rather than relying on memory. Record the search date and queries.

## Search log

`literature/search_log.md` should contain one entry per search wave:

- question or claim IDs motivating the search;
- databases or search tools;
- exact queries;
- date;
- candidate records found;
- inclusion and exclusion decisions;
- unresolved sources;
- next source-level checks.

## arXiv source requirement

For a load-bearing arXiv version used in this native programme, preserve its source archive when available and permitted. Use the checked versioned ID below. For a journal, textbook or Stacks input, record its own edition, location and passage in the source map. No arXiv counterpart is required for these inputs.

```bash
python <skill-dir>/scripts/fetch_arxiv_source.py \
  --problem-dir <problem-dir> \
  --arxiv-id <id>
```

The script:

- restricts network retrieval to arXiv hosts;
- downloads the source payload;
- safely extracts archives without path traversal;
- normalizes all source material into `source.zip`;
- retains extracted `.tex`, bibliography, and auxiliary source files under `src/`;
- writes metadata and SHA-256 hashes;
- updates `literature/arxiv/manifest.json` atomically.

Do not delete the zip after extraction. The zip is the preserved source snapshot.

## arXiv ID handling

Accept modern IDs such as `2401.01234`, versioned IDs such as `2401.01234v2`, and legacy IDs such as `math/0301234`. Record the exact version inspected for every use.

## Source availability failures

When source retrieval fails:

1. record URL, timestamp, error, and attempted version;
2. try an author or institutional source;
3. preserve an accessible PDF or TeX source when legally and technically available;
4. mark the source audit incomplete until the theorem statement is checked;
5. do not accept a load-bearing claim based only on title, abstract, or metadata.

## Theorem source map

Use `literature/theorem_source_map.json` for each application. This fictional schema example illustrates an arXiv entry. Supply the real bibliographic key and locator, and use the actual edition or tag for other sources.

```json
{
  "source_use_id": "U0001",
  "bibliographic_key": "AuthorYear",
  "arxiv_id": "2401.01234v2",
  "source_path": "literature/arxiv/2401.01234v2/src/main.tex",
  "theorem_label": "Theorem 3.7",
  "exact_scope_summary": "...",
  "hypotheses": ["..."],
  "conclusion": "...",
  "direction": "...",
  "ambient_category": "...",
  "manuscript_claim_ids": ["C004"],
  "hypothesis_match": "...",
  "audited_by": ["agent-id"],
  "status": "verified|mismatch|unresolved"
}
```

## Citation discipline

- Cite a result at the point of use.
- Distinguish a source theorem from a new deduction.
- State any specialization, base change, coefficient change, dualization, completion, compactification, or genericity restriction.
- Verify that theorem direction is correct; a necessary condition cannot be used as sufficient.
- Check numbering against the downloaded version.
- Keep bibliography keys stable across proof capsules.

Maintain a linked entry for each regularly used paper. Keep its checked edition, definitions, assumptions, results, relevant proof steps, open questions and applications current. On a new use or changed edition, revisit the passage and update affected claims, wiki links and formal obligations. Preserve old versions and stable IDs. An explicitly read-only review returns proposed changes.

## Literature agents

Fast literature scouts may locate and extract candidates. A deeper source auditor must verify every load-bearing theorem. A source scout's summary is not itself source-level evidence.
