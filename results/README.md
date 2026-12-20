# Experimental evidence

`pilot.jsonl`: 60 exploratory trials, ten seeds per prime. Its manifest records
dirty code before the content-hash resume improvement. Keep it as pilot evidence;
start a fresh output rather than resuming it with the revised runner.

`final.jsonl`: 600 preregistered trials, seeds 1000-1099 per prime; all complete.
The final manifest records code revision `9df9cc3dd9b7751e92c257b47b447beb85c55a04`
and a clean working tree/code state at collection. Later documentation commits
include the resulting data without changing the experimental code/configuration.
Raw trial times include hash search and independent verification, excluding I/O.

`larger-primes.jsonl`: a separate exploratory extension with ten seeds (2000-2009)
at each of p=1,000,000,007 and p=2,147,483,647. Its limits are 500,000 unique
samples or 30 seconds per search. All 20 trials completed with independently
verified certificates. Median unique samples were 46,344 and 37,101.5;
median times were 1.464 and 1.737 seconds, respectively. The sample medians
are noisy with ten runs and should not be pooled with the 100-seed final
campaign. The manifest records the clean collection revision and environment.
Regenerate its summary and figures from the repository root:

```sh
uv run python -m champ_experiment plot --input results/larger-primes.jsonl
```

`report-analysis/` overlays the two campaigns for the PDF without combining
their trial summaries. Blue points use 100 trials per prime; orange points use
ten. Rebuild those figures from both raw JSONL files with:

```sh
uv run python report/plot_report.py
```

Each successful trial references its certificate in the adjacent campaign
certificate directory. `certificates/example.json` is the p=101 seed=0 demo.
The campaign `*-analysis/` directories contain deterministic summary values and
two figures generated from raw data; elapsed-time measurements themselves vary.
To re-render figures, run `uv run python -m champ_experiment plot --input
results/final.jsonl` from the repository root.

Manifest timestamps are UTC; project notes use the local date 2026-12-18
(Europe/Kyiv). The UTC collection timestamp falls on 2026-12-17.
No C differential check or search at submitted primes is included.
