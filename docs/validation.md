# Validation scope

## Current evidence

The suite has 54 deterministic tests. All pass with the locked environment;
Ruff lint and formatting checks also pass. The original campaign used 38 tests
and produced 600 independently replayed collisions. A clean clone reproduced
all original messages and deterministic counters. Later tests do not modify
those archived results or claim they were used before collection.

## Added after test review

- Enumerate every half-word at p=3,5,7,13,17, check the p+2 class bound,
  commutation within classes, distinct swapped messages and complete digests.
- Disable the hash/search routines during replay to detect unintended verifier
  dependence. Replay the paper's published matrix/inverses in both byte orders.
- Exercise the real CLI for demo/replay, both encodings, exhaustion, composite
  moduli and malformed JSON, including exit codes.
- Interrupt a campaign after its first record and resume only missing trials.
  Preserve error outcomes and reject changed source or tampered certificates.
- Force duplicate draws and advance a controlled clock mid-search to check
  accounting and timeout behavior without wall-clock assertions.

These checks support the declared reduced-prime collision experiments. They do
not prove the asymptotic theorem or establish C implementation conformance.
The main missing independent comparison is differential testing against the
pinned upstream C implementation at submitted parameters. No full-size search
or mitigation result is claimed.

## Reproduction

```sh
uv sync --locked
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
```

The campaign content hash includes tests. Use a new output with the expanded
suite, rather than resuming the original archived campaign. This intentionally
keeps the original collection provenance unchanged.
