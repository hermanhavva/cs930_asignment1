# Campaign design and pilot decision

The pilot used ten seeds (0–9) at each of six increasing primes. All 60
trials succeeded. Median times ranged from about 0.00019 to 0.159 seconds;
the largest prime was comfortably below the five-second per-trial budget.
The pilot ran with uncommitted experimental code and is exploratory evidence;
its manifest records that state. A later provenance check added code-content
hashing, so start a fresh output to rerun the pilot with the current runner.

Before final collection, retain all six primes and freeze 100 new seeds
(1000–1099) per prime in `final.json`. Budgets: 100,000 unique half-words and
five seconds per trial, checked between draws. The direct palindrome method
is used throughout. No prime/seed selection follows final outcomes.

Run commands from the repository root. `benchmark` defaults to a timestamped
JSONL path under `results/runs/`; use a fresh explicit `--output` to name a run.
The `plot` command creates a new timestamped analysis directory unless you pass
an unused `--output` directory. Resume accepts the same configuration,
source/configuration content and Python/dependency versions; documentation-only
commits may follow collection. The initial collection revision stays recorded.
One process owns an output; concurrent writers are not supported.

Raw JSONL includes every completed, exhausted or error trial. Certificates are
stored alongside it. Summaries explicitly label success-only quantiles and also
show exhausted/error counts. Error rows are retained and not silently retried;
use a new output after fixing the cause. Interrupted unrecorded trials rerun
with the same seed; a malformed partial line stops resume for manual inspection.
Exact messages and sample counts should reproduce; timings vary by machine.

Storage counts are class dictionary records, not process memory; the half-word
seen set is additional O(sqrt(p)) storage. Runtime includes independent replay,
but excludes writing certificates/JSONL and plotting. The timeout is not a hard
preemption guarantee. No C-reference differential checks have been performed.
