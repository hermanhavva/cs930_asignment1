# CHAMP collision experiment

A reproduction of Freeman Slaughter's commuting-palindrome attack, ePrint
2026/2713. Searches use the submitted generators and reduced odd primes.
The final campaign found **600/600 verified collisions** across six primes.
No full-parameter search or mitigation result is claimed.

## Setup and checks

From this repository's root, use Python 3.13 and [uv](https://docs.astral.sh/uv/):

```sh
uv sync --locked
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

There are 54 deterministic tests, including the published 144-bit collision,
algebraic identities at submitted primes, encoding and malformed inputs,
seeded search, exhaustive small-field classes, verifier independence, CLI
failures, negative certificates, interruption/resume and campaign integrity. No timing
assertions or numeric coverage threshold are imposed.

## Find and replay a collision

```sh
uv run python -m champ_experiment demo
uv run python -m champ_experiment demo --prime 101 --seed 0 --output /tmp/champ-demo.json
uv run python -m champ_experiment verify /tmp/champ-demo.json
```

The default demo finds distinct 32-bit messages `6bd6d42b` and `d42b6bd6`
with full digest `6263373c`, after 14 unique samples. Hexadecimal storage
always accompanies an explicit bit length. Leading zero bits are preserved;
unused trailing storage bits must be zero. Full digest byte order is explicit:
`--encoding little` (default, reference style) or `--encoding big` (spec style).
This encoding relation is tested; no C-reference differential test was run.

Demo exit codes: 0 for a verified collision, 2 for budget exhaustion, 1 for
invalid input. `verify` returns 0 only after replaying both original messages
and comparing their complete products/digests; class labels are not proof.

## Reproduce experiments and figures

Campaign collection requires a Git checkout to record revision/provenance.
Use a fresh output for new timings:

```sh
uv run python -m champ_experiment benchmark --config experiments/final.json --output results/reproduction.jsonl
uv run python -m champ_experiment plot --input results/reproduction.jsonl
```

The archived final campaign used the original collection-time source and
38-test suite. Tests contribute to the provenance hash, so the expanded suite
requires a fresh output for collection. The default output is `results/final.jsonl`. Reusing an output resumes it
without duplicating finished trials. Source/configuration and environment must
match the manifest. A docs-only commit may follow collection. One process may
write each output; incomplete malformed JSONL lines require inspection.

[Campaign design](experiments/README.md) records the pilot and frozen seeds.
[Raw final data](results/final.jsonl), [manifest](results/final.manifest.json),
[summary](results/final-analysis/summary.json) and per-trial certificates are
versioned. The report figures show median/IQR for the six original primes and
the two larger pilot primes, with their separate trial counts. Budgets and
error/exhaustion outcomes are retained. Expected sample counts and messages
are reproducible; timings vary by machine. Mathematical guarantees and measured
reduced-prime scaling are separate evidence.

## Structure and contribution conventions

- `src/champ_experiment/champ.py`: exact field arithmetic and bit messages.
- `attack.py`: pure seeded/bounded search returning results.
- `verify.py`: portable certificates and separate direct replay.
- `experiments.py`: manifests, JSONL persistence, summaries and figures.
- `__main__.py`: CLI handling; `tests/`: deterministic verification.
- `experiments/`, `results/`, `docs/`, `report/`: configurations, evidence,
  decisions/source provenance and submission materials.

Use four spaces, Ruff formatting, snake_case functions and type annotations
for module interfaces. Keep mathematical computation separate from filesystem
orchestration; prefer plain functions and immutable records over speculative
frameworks. Tests should cover a mathematical invariant or observable failure.
Work on a non-main branch. Commit subjects use `feat:`, `fix:`, `test:` or
`docs:` plus a clear imperative summary.
PRs should describe the change, source attribution and validation commands;
include figure comparisons when changing analysis.

## Report and remaining student work

The four-page [report draft](report/report.pdf) has [editable source](report/report.md).
Rebuild it without changing the experiment environment:

```sh
uv run --no-project --with reportlab==4.4.9 python report/build_report.py
```

The source uses a small Markdown subset handled by the builder. The report
and [AI log](docs/ai-log.md) explicitly mark personal verification as pending.
Complete those checks, update the authorship declaration honestly, and record
your own 3-5-minute narration using the [video outline](report/video-outline.md).
The outline is not a video. Before submission choose an archive or an exact
public commit; no pushing or publication has been performed.

See [the plan](docs/PLAN.md), [ADRs](docs/adr/) and
[source provenance](docs/references/README.md) for scope and limitations.
