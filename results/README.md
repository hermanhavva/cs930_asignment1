# Experimental evidence

`pilot.jsonl`: 60 exploratory trials, ten seeds per prime. Its manifest records
dirty code before the content-hash resume improvement. Keep it as pilot evidence;
start a fresh output rather than resuming it with the revised runner.

`final.jsonl`: 600 preregistered trials, seeds 1000-1099 per prime; all complete.
The final manifest records code revision `9df9cc3dd9b7751e92c257b47b447beb85c55a04`
and a clean working tree/code state at collection. Later documentation commits
include the resulting data without changing the experimental code/configuration.
Raw trial times include hash search and independent verification, excluding I/O.

Each successful trial references its certificate in the adjacent campaign
certificate directory. `certificates/example.json` is the p=101 seed=0 demo.
The `*-analysis/` directories contain deterministic summary values and two
figures generated from raw data; elapsed-time measurements themselves vary.
To re-render figures, run `uv run python -m champ_experiment plot --input
results/final.jsonl` from the repository root.

Manifest timestamps are UTC; project notes use the local date 2026-12-18
(Europe/Kyiv). The UTC collection timestamp falls on 2026-12-17.
No C differential check or search at submitted primes is included.
