# ADR 0003: Produce bounded, seeded experiments and replayable certificates

Status: Accepted (2026-12-18); implementation authorized.

## Context

A single toy collision illustrates the attack but does not establish empirical reliability or scaling. Failed runs and search overhead can bias reported results if omitted.

## Decision

Separate fast correctness tests from benchmark campaigns. Store configurations and seeds before final runs. Target at least 100 independent trials per selected prime, with explicit sample/time limits. Use a local pseudorandom generator per trial; no global randomness or cryptographic entropy is required for this public search experiment.

Write append-only JSONL trial records containing configuration, seed, revision, environment, outcome, unique class evaluations, duplicate draws, peak stored class records, elapsed time, and explicit budgets. Defer field-operation instrumentation and process-memory profiling. Store both messages, bit lengths, digest, encoding mode, and prime for each successful certificate. Preserve budget exhaustion and errors.

Use a pilot to select approximately 4–6 primes, then freeze the final configuration and seed list. Retain seed/revision/environment metadata and working-tree state. Generate two primary figures: samples versus prime size and runtime versus prime size, with spread and trial counts. Treat the square-root result as a bound, not an exact timing prediction. Omit an ordinary random-message baseline from the core.

Generate summaries and figures from raw records. Show trial count and uncertainty; distinguish expected complexity, observed measurements, and extrapolation. Report censored runs rather than silently averaging successful trials alone.

## Alternatives

- One successful seed: insufficient evidence of robustness.
- Timing assertions in CI: fragile and environment-dependent.
- Saving plots without raw records: difficult to audit or regenerate.

## Consequences

Results can be replayed and explained during defense. Selected raw data and figures are versioned; large exploratory output and downloaded dependencies are ignored. Exact reproducibility of messages and counters is expected; wall-clock timing is not.
