# Domain Metric Playbooks

These are starting points. The active goal contract owns final metric definitions.

## Computational Experiments

Direct metrics can include accuracy, loss, runtime, memory, convergence error, simulation residual, numerical stability, calibration error, benchmark score, or proof obligation discharge.

Guardrails often include leakage checks, compute budget, reproducibility across seeds, memory limits, dependency pinning, and failure counts.

Full-run gates usually require declared data split, fixed seeds or repeated seeds, environment capture, raw-to-result recomputation, and an untouched final target if development evidence shaped later loops.

## Robotics And Embodied Systems

Direct metrics can include task success rate, collision count, intervention count, latency, energy, localization drift, path length, recovery time, or safety margin.

Guardrails include hardware limits, scenario coverage, fault handling, operator safety, simulation-to-real boundary, and failure taxonomy.

Full-run gates require scenario manifests, trial counts, failure class taxonomy, environment state, logs, sensor configuration, and hardware or simulation boundary.

## Wet Lab And Biology

Direct metrics can include yield, purity, viability, expression level, assay signal, error rate, time to protocol completion, or endpoint outcome.

Guardrails include controls, batch effects, contamination checks, reagent lots, safety limits, ethical approvals, and sample provenance.

Full-run gates require protocol version, sample count, inclusion/exclusion rules, positive and negative controls, instrument settings, raw measurements, and statistical acceptance rule.

## Physical Sciences And Engineering

Direct metrics can include measurement error, efficiency, stress, temperature, voltage, frequency response, material property, calibration residual, or model-data mismatch.

Guardrails include uncertainty, calibration, instrument drift, environmental conditions, unit checks, safety margins, and standards compliance.

Full-run gates require instrument metadata, calibration records, repeated measurements, raw data, uncertainty model, and sensitivity analysis when relevant.

## Literature Review And Theory Synthesis

Direct metrics can include reproducible search coverage, included study count, unresolved source count, claim support ratio, inter-rater agreement, contradiction count, or theory obligations discharged.

Guardrails include database scope, query reproducibility, inclusion criteria, citation support, source quality, and separation between exploratory and confirmatory claims.

Full-run gates require database names, exact queries, dates, screening table, exclusion reasons, extraction schema, source quality notes, and claim ledger.

## Mathematics And Theory

Direct metrics can include number of theorem obligations discharged, number of counterexample searches passed, formal checker pass, consistency of definitions, equivalence checks, proof-gap count, or reviewer blocker count.

Guardrails include notation drift, hidden assumptions, domain restrictions, branch cases, units when applied, and executable/formal interpretation when possible.

Full-run gates require explicit definitions, assumptions, theorem statement, proof steps, edge cases, counterexample search or formal check when feasible, and mathematician or technical reviewer pass for substantial claims.

## Paper Writing

Direct metrics can include unsupported claim count, blocker count, build success, unresolved citation count, table/figure consistency, reviewer PASS status, and prompt-to-artifact coverage.

Guardrails include no invented results, no stale PDFs, no undefined variables, no hidden limitations, and no prose that claims more than the data supports.

Full-run gates require source and rendered artifact, build logs, claim ledger, recomputation where applicable, reviewer logs, and final source/PDF synchronization.
