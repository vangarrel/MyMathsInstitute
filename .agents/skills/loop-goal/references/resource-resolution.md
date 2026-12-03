# Resource Resolution Playbook

A missing resource is not an automatic stop. It creates a resource-resolution loop.

## Missing Dataset

1. Define target variables, population, resolution, date range, license, quality gate, and minimum sample size.
2. Search public archives, government portals, institutional repositories, benchmark suites, paper supplements, code repositories, and domain databases.
3. Register candidate data with `scripts/register_dataset.py`.
4. Record license, source URL or DOI, version, checksum, and known limitations.
5. Reject data that cannot satisfy the goal gate or violates license, privacy, safety, or ethics constraints.
6. If no valid data exists, record why and propose data collection, simulation only if allowed, or a revised goal.

## Missing Paper Or Paywall

Search for preprints, arXiv, institutional repositories, accepted manuscripts, author pages, code repositories, datasets, reviews, and citation graphs. Record what was found and what remains unresolved. Do not fabricate details from inaccessible papers.

## Missing API

Look for local libraries, command-line tools, open-source implementations, local models, formal packages, public datasets, or a smaller deterministic substitute. If external API access is essential, record credential or policy blocker and continue only within allowed routes.

## Missing Algorithm

Search primary sources, reference implementations, pseudocode, package documentation, theorem statements, and simpler baselines. Implement locally when feasible. Use a baseline loop if the full algorithm is not available yet.

## Missing Compute

Run `probe_compute.py`. Use GPU or accelerator when available and beneficial. If only CPU is available, smoke or pilot runs may proceed, but accepted full-run claims need the full-run gate or a documented final-proof substitute.

## Missing Approval Or Safety Boundary

Stop execution of unsafe or regulated actions. Record required approval, safer substitute, or scope change. The loop may continue only with safe analysis, simulation, literature, or planning work.
