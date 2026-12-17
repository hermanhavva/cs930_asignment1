# CHAMP collision experiment

An educational reproduction of the commuting-palindrome attack from Freeman
Slaughter's *CHAMPing at the Bit* (ePrint 2026/2713). Reduced-prime experiments
are separate from claims about submitted CHAMP parameters.

## Setup and checks

From this repository, install [uv](https://docs.astral.sh/uv/) and use Python 3.13:

```sh
uv sync --locked
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Source lives in `src/champ_experiment/`; deterministic tests in `tests/`.
Use four spaces, type annotations for module interfaces, snake_case functions,
and immutable records for values. Keep mathematical computation separate from
filesystem orchestration. No numeric test coverage threshold is imposed; tests
exercise published fixtures, algebraic identities, malformed inputs and replay.

See [the implementation plan](docs/PLAN.md), [ADRs](docs/adr/) and
[source provenance](docs/references/README.md). Local commits follow the plan's
`docs:` and `feat:` conventions; include checks and relevant source attribution
in change descriptions. Later stages add search, experiments and report materials.
