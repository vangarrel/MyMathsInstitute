# Sources, lookup, and versions

## Primary entry points

- Original text: https://stacks.math.columbia.edu/
- Stable item: `https://stacks.math.columbia.edu/tag/TAG`
- Tag conventions: https://stacks.math.columbia.edu/tags
- Announcement: https://axiommath.ai/research/the-stacks-project-formalized/
- Axiom browser: https://stacks.axiommath.ai/
- Formal source: https://github.com/AxiomMath/Stacks
- Scope: https://github.com/AxiomMath/Stacks/blob/main/formalization.yaml
- Review conventions: https://github.com/AxiomMath/Stacks/blob/main/CONTRIBUTING.md
- Lean checking: https://lean-lang.org/doc/reference/latest/ValidatingProofs/

Recheck live metadata. Treat announcements as maintainer claims, not independent rebuilds or theorem-by-theorem audits.

## Release observations, 7 November 2026

The project distinguishes human-reviewed `StacksCore` and AI-written `StacksFrontier` awaiting that review. Its metadata specifies a source snapshot, chapters 1–109, and exclusions for exercises and obsolete chapters. The original Stacks website continues to evolve; preserve its source snapshot.

The README named Lean 4.34.0-rc2, while the live toolchain inspected during skill creation named 4.35.0. Read `lean-toolchain`, `lakefile.toml`, and `lake-manifest.json` from the same revision. Do not hardcode either version or upgrade dependencies merely to get a proof to compile.

The website snapshot and current repository dependencies can differ. Its summary included `CONDITIONAL`, `PARTIAL`, and `WRONG` buckets. Interpret individual declarations: a source-proof correction can retain the original theorem, and a tag can span several declarations. Do not convert metadata labels into mathematical verdicts.

A maintenance check on 11 November 2026 read [revision c496df0](https://github.com/AxiomMath/Stacks/tree/c496df0d9beea9deaeabcea8492605f9a0a2313b): its toolchain pins Lean `v4.35.0` and its lock pins Mathlib `56a005855ea17e0b0958f73ec801ae140b0a1679`. This is a dated observation, not a version to impose on future projects. An installed release candidate does not match that release pin.

## Find a declaration

The documented annotations are `@[stacks TAG]`, optionally with a clause comment, and `add_to_stacks TAG` for Mathlib results. The README documents `#stacks_tags` and `#stacks_tags!` for listing registered declarations/statements after importing the appropriate infrastructure. An umbrella `import Stacks` can be expensive; start with source search and the website.

For a local checkout:

```bash
python3 /absolute/path/to/skill/scripts/stacks_probe.py environment --repo /absolute/path/to/Stacks
python3 /absolute/path/to/skill/scripts/stacks_probe.py tag --repo /absolute/path/to/Stacks 02LS
```

The helper finds candidate annotation lines, not parsed declarations or verified proofs. Read surrounding namespaces, assumptions, and clauses. Search the locked Mathlib checkout when a registration points there. Zero candidates do not establish absence of coverage.

To search a result already registered in Mathlib, pass that actual pinned checkout as `--repo`, for example `--repo /path/to/Stacks/.lake/packages/mathlib`. The helper searches `Mathlib/` when it exists at the supplied root and records the `Mathlib` provenance. It does not silently traverse every dependency of a Stacks checkout. If the locked dependency is absent locally, retrieve its source at the exact lock revision and record that execution remains unavailable.

Use `rg --files` and focused `rg -n` searches. If repeated work warrants an index, key it by `(tag, clause, formal revision, declaration)` rather than assuming one declaration per tag.

## Website data access

Use ordinary search/source links first. During inspection, the root HTML had a `data-base` attribute, and the frontend loaded these JSON paths relative to that base:

- `api/summary.json`: generation time, revisions, aggregate metadata;
- `api/entity/TAG.json`: a tag and dependencies;
- `api/source/TAG.json`: source mappings;
- `api/library.json`: the larger index.

This is observed implementation data, not a documented stable API. Discover the base from current HTML, validate schemas, and record exact URLs and revisions. Prefer tag requests to bulk downloads. Fall back to source search if the interface changes. Do not hardcode a dated CDN URL or treat `uses_sorry: false` as an axiom audit of a new proof.

The original Stacks API is documented at https://stacks.math.columbia.edu/api. It offers `/data/tag/TAG/content/statement`, `/data/tag/TAG/content/full` (HTML with LaTeX), and `/data/tag/TAG/structure`. The page describes the interface as unstable and asks prospective API users to contact maintainers. Prefer public tag pages or a local snapshot for routine audits; do not automatically contact anyone or launch bulk integration work.

## Reproducibility record

Record available manuscript hashes/locations; Stacks tags, clauses, source revisions or retrieval times; formal revisions, modules, declarations, review tiers; website generation/compiled-index revisions; actual toolchain and Mathlib lock; manifest hash and local changes; checked-source hash, commands, logs, and axiom policy.

Record missing fields as `unknown` and narrow the evidence claim. A `main` URL is a locator, not a reproducible pin. Keep credential-bearing remote URLs out of logs.

## Navigation examples

In the inspected release, tag 02LS mapped to `AlgebraicGeometry.IsFinite.iff_isProper_and_locallyQuasiFinite` in `Mathlib.AlgebraicGeometry.ZariskisMainTheorem`, covering only clauses (1) and (3); other declarations covered more. Resolve its current name/type in the actual lock before using it.

Tag 03W0 is conditional in the original text: https://stacks.math.columbia.edu/tag/03W0. Its formal theorem also takes substantial mathematical inputs as ordinary hypotheses. This illustrates why an acceptable axiom list does not discharge assumptions appearing in the theorem type.
