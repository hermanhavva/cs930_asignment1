"""Plot the original campaign and larger-prime pilot together for the report.

Run: uv run python report/plot_report.py
"""

import argparse
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from champ_experiment.experiments import read_records, summarize, timestamped_run_path

ROOT = Path(__file__).resolve().parents[1]


def draw_group(axis, rows, metric, *, color, label, connect):
    rows = [row for row in rows if row[metric]]
    x = [row["prime"] for row in rows]
    median = [row[metric]["median"] for row in rows]
    axis.errorbar(
        x,
        median,
        yerr=[
            [row[metric]["median"] - row[metric]["q25"] for row in rows],
            [row[metric]["q75"] - row[metric]["median"] for row in rows],
        ],
        fmt="o-" if connect else "o",
        color=color,
        capsize=4,
        markersize=5,
        linewidth=1.5,
        label=label,
    )
    return x


def power_label(prime):
    exponent = math.log2(prime)
    if abs(exponent - round(exponent)) < 0.005:
        return rf"$2^{{{round(exponent)}}}$"
    return rf"$2^{{{exponent:.2f}}}$"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, help="new directory for the redrawn figures"
    )
    args = parser.parse_args()
    target = args.output or timestamped_run_path(ROOT / "results", "report-analysis")
    if target.exists():
        parser.error(f"output directory already exists: {target}")
    original = summarize(read_records(ROOT / "results" / "final.jsonl"))
    pilot = summarize(read_records(ROOT / "results" / "larger-primes.jsonl"))
    for rows, expected_primes, expected_trials in (
        (original, 6, 100),
        (pilot, 2, 10),
    ):
        if len(rows) != expected_primes or any(
            row["trials"] != expected_trials
            or row["outcomes"] != {"complete": expected_trials}
            for row in rows
        ):
            raise ValueError("report figures require complete archived campaigns")
    target.mkdir(parents=True, exist_ok=False)

    for metric, ylabel, title, filename in (
        (
            "success_only_samples",
            "Unique palindrome samples",
            "Samples to first verified collision",
            "samples.png",
        ),
        (
            "success_only_seconds",
            "Elapsed seconds (includes verification)",
            "Time to first verified collision",
            "runtime.png",
        ),
    ):
        figure, axis = plt.subplots(figsize=(7.4, 4.2), layout="constrained")
        x = draw_group(
            axis,
            original,
            metric,
            color="#2c78b2",
            label="Original campaign: 100 trials per prime",
            connect=True,
        )
        x += draw_group(
            axis,
            pilot,
            metric,
            color="#be5b27",
            label="Larger-prime pilot: 10 trials per prime",
            connect=False,
        )
        for index, row in enumerate(pilot):
            median = row[metric]["median"]
            if filename == "samples.png":
                value = f"{median:,.1f}" if median % 1 else f"{median:,.0f}"
            else:
                value = f"{median:.3f} s"
            axis.annotate(
                value,
                (row["prime"], median),
                xytext=(-8, 10 if index == 0 else -17),
                textcoords="offset points",
                ha="right",
                fontsize=9,
                color="#9e451c",
                fontweight="bold",
            )
        if filename == "samples.png":
            axis.plot(
                sorted(x),
                [math.sqrt(p) for p in sorted(x)],
                "--",
                color="#747f89",
                linewidth=1.2,
                label="sqrt(p) scale reference",
            )
        axis.set_xscale("log", base=2)
        axis.set_yscale("log")
        axis.set_xticks(x, [power_label(p) for p in x])
        plt.setp(axis.get_xticklabels(), rotation=35, ha="right", fontsize=9)
        axis.set(xlabel="Prime p (approximate powers of 2)", ylabel=ylabel, title=title)
        axis.grid(alpha=0.2)
        axis.legend(fontsize=9, loc="upper left")
        figure.savefig(target / filename, dpi=180)
        plt.close(figure)
    print(target)


if __name__ == "__main__":
    main()
