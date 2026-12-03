---
name: curate-math-research
description: "Organize an existing mathematics research project: identify current TeX results, reconcile claim and review status, archive superseded drafts, and maintain a clear project index. Use for research-folder or result curation, not a new proof search or an ordinary paper summary."
---

# Curate mathematics research

Make the existing mathematics easy to find and assess. Preserve the requested target and the project's notation, source conventions, and history. A request for an inventory or recommendations alone does not authorize file reorganization.

## Recover the current state

Read project instructions, the current index, authoritative TeX sources and included files, bibliography, proof records, unresolved objections, and relevant build or formal logs. Inspect Git status when applicable. Treat filenames such as `final`, timestamps, summaries, and prior review acceptance as leads, not proof of current correctness.

For each main result record its exact statement and hypotheses, source location, relation to the original target, dependencies, and evidence. Keep mathematical status (proved, conditional, refuted, unresolved), review status, formal coverage, and build status separate. Record provenance for any status carried forward; do not assert a fresh proof audit when only organizing files.

When records disagree, check the owning source and relevant argument. An altered theorem is not covered merely because an older draft passed review. An unread citation remains unchecked, not refuted. If the remit includes [proof repair](../discover-prove-math/SKILL.md) or [validity review](../evidence-backed-paper-review/SKILL.md), pass the exact claim, source version and disputed inference to that skill. Return the result to the existing project record.

## Organize with minimal disruption

Prefer one clear entry point linking current results, supporting computations, source material, unresolved work, and historical drafts. Reuse the existing layout if it serves this purpose. Keep stable paths and labels used by collaborators or scripts; update references if a move is actually needed.

Preserve original inputs and frozen proof/review snapshots. Mark wrong or superseded arguments visibly and link to the correction or unresolved obligation. A reversible archive is preferable when a file may preserve useful mathematics or provenance. Check callers before moving or removing anything; delete only within the user's actual authorization and applicable execution permissions.

If a status correction affects an abstract, theorem list, README, or downstream result, reconcile those presentations with the supported scope. Retain the original target explicitly when only a special case is proved. Do not rewrite old review reports to approve new bytes.

## Deliver a usable research entry point

Keep mathematical statements and proofs in the project's TeX sources. Use a concise project index for where to read first, what is established, conditional, refuted, or unresolved, how to rebuild the current artifact, and the next precise obligation. Avoid creating parallel ledgers when an existing one suffices.

Check links, TeX includes, bibliography and asset paths after reorganization. Rebuild affected deliverables when their sources or build paths change; distinguish an actual successful build from an old PDF. Review changed rendering when relevant. Do not require a rebuild for an index-only correction.

Respect repository conventions and existing authorization when curating Git history or remote records. Local organization alone does not require a new repository, publication, or messages to collaborators. Report the canonical entry point, substantive status corrections, moved or archived material, checks run, and remaining uncertainty.
