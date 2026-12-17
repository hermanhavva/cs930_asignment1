# ADR 0004: Keep external evidence, project history and AI verification traceable

Status: Accepted (2026-12-18); implementation authorized.

## Context

The assignment evaluates attack understanding, source attribution, AI verification, and reproducibility. Upstream findings evolve and downloaded collision pairs are not our own search output.

## Decision

Pin source revisions and artifact SHA-256 hashes. Record author credit and license information before copying upstream material. Keep references in provenance notes and label external collision fixtures separately from locally generated certificates. Run a documented subset of upstream tooling rather than importing the entire harness into our implementation.

Use the five planned milestone commits from PLAN.md, with genuine follow-up fixes when necessary, with implementation and its meaningful tests together. Record actual AI model/version information when available, dates, tasks, corrections, and verification evidence as work happens. Mark unavailable metadata explicitly rather than guessing. The report includes at least two concrete AI assistance stages and genuine errors, or independently checked nontrivial invariants if no errors arise.

Prepare English materials within approximately half a day, with complete implementation by the assistant and a time-boxed bonus only after the core. Deliver editable report source, a 3–4-page PDF, reproducible code/tests, and a 3–5-minute video. Include the required AI-use percentage estimate with an explanation of its basis. Link a fixed public commit or provide an archive for submission.

## Consequences

A reviewer can distinguish our implementation, upstream results, and theoretical claims. A clean checkout must reproduce the documented checks and figures. Finishing the project requires the narrated video; a script or outline alone does not satisfy that deliverable. No commits, tags, pushes, or external publication occur merely because they are listed in the plan.
