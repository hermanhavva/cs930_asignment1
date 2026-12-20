"""Campaign orchestration, append-only raw records, and analysis.

The search has no I/O. This module owns configuration, provenance and storage.
Only completed records are resumable; an interrupted search is rerun with its
original seed. A damaged partial JSONL line is reported rather than discarded.
"""

import hashlib
import importlib.metadata
import json
import math
import os
import platform
import subprocess
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from .attack import half_word_length, search
from .champ import Champ
from .verify import Certificate, verify


def read_config(path: Path) -> dict:
    config = json.loads(path.read_text())
    required = {
        "schema",
        "campaign",
        "primes",
        "seeds",
        "encoding",
        "max_samples",
        "timeout_seconds",
    }
    if not isinstance(config, dict) or set(config) != required:
        raise ValueError("configuration has missing or unknown fields")
    if config["schema"] != 1 or not isinstance(config["campaign"], str):
        raise ValueError("unsupported configuration")
    for key in ("primes", "seeds"):
        values = config[key]
        if (
            not isinstance(values, list)
            or not values
            or any(type(value) is not int for value in values)
            or len(set(values)) != len(values)
        ):
            raise ValueError(f"{key} must be a nonempty list of distinct integers")
    for prime in config["primes"]:
        Champ(prime, config["encoding"])
    if type(config["max_samples"]) is not int or config["max_samples"] < 1:
        raise ValueError("max_samples must be positive")
    timeout = config["timeout_seconds"]
    if type(timeout) not in (int, float) or not 0 < timeout < float("inf"):
        raise ValueError("timeout_seconds must be finite and positive")
    return config


def _git(*arguments: str) -> str:
    return subprocess.check_output(["git", *arguments], text=True).strip()


def _config_hash(config: dict) -> str:
    return hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()


def _code_hash() -> str:
    paths = [Path("pyproject.toml"), Path("uv.lock")]
    for root, pattern in (
        ("src", "*.py"),
        ("tests", "*.py"),
        ("experiments", "*.json"),
    ):
        paths.extend(Path(root).rglob(pattern))
    digest = hashlib.sha256()
    for path in sorted(paths):
        digest.update(path.as_posix().encode() + b"\0" + path.read_bytes() + b"\0")
    return digest.hexdigest()


def read_records(path: Path) -> list[dict]:
    if not path.exists():
        return []
    records = []
    seen = set()
    for number, line in enumerate(path.read_text().splitlines(), start=1):
        try:
            row = json.loads(line)
            identity = row["prime"], row["seed"]
            if identity in seen:
                raise ValueError("duplicate trial")
            if row["status"] not in ("complete", "exhausted", "error"):
                raise ValueError("unknown trial status")
            seen.add(identity)
            records.append(row)
        except (ValueError, KeyError, TypeError) as error:
            raise ValueError(
                f"invalid trial record at line {number}: {error}"
            ) from error
    return records


def timestamped_run_path(parent: Path, name: str) -> Path:
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    return parent / "runs" / f"{stamp}-{name}"


def run_campaign(config_path: Path, output: Path, *, allow_dirty: bool = False) -> dict:
    config = read_config(config_path)
    revision = _git("rev-parse", "HEAD")
    code_hash = _code_hash()
    dependencies = {
        name: importlib.metadata.version(name)
        for name in ("matplotlib", "numpy", "pytest")
    }
    code_state = _git(
        "status",
        "--porcelain",
        "--",
        "src",
        "tests",
        "experiments",
        "pyproject.toml",
        "uv.lock",
    )
    if code_state and not allow_dirty:
        raise ValueError(
            "commit code/configuration before collection; pilot may use --allow-dirty"
        )
    manifest_path = output.with_suffix(".manifest.json")
    fingerprint = _config_hash(config)
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text())
        if (
            manifest["config_sha256"] != fingerprint
            or manifest.get("code_sha256") != code_hash
            or manifest["code_state"] != code_state
        ):
            raise ValueError("campaign configuration or code changed; use a new output")
        if (
            manifest["python"] != sys.version
            or manifest["dependencies"] != dependencies
        ):
            raise ValueError("Python/dependency versions changed; use a new output")
        revision = manifest["code_revision"]
    else:
        if output.exists():
            raise ValueError("raw output exists without its campaign manifest")
        manifest = {
            "schema": 1,
            "created_utc": datetime.now(UTC).isoformat(),
            "code_sha256": code_hash,
            "config": config,
            "config_sha256": fingerprint,
            "code_revision": revision,
            "code_state": code_state,
            "working_tree_state": _git("status", "--porcelain"),
            "command": sys.argv,
            "python": sys.version,
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "cpu_count": os.cpu_count(),
            "dependencies": dependencies,
        }
        output.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    records = read_records(output)
    expected = {(p, seed) for p in config["primes"] for seed in config["seeds"]}
    for row in records:
        if (
            (row["prime"], row["seed"]) not in expected
            or row["config_sha256"] != fingerprint
            or row["code_revision"] != revision
        ):
            raise ValueError("raw record does not belong to this campaign")
        if row["status"] == "complete":
            certificate = Certificate.from_dict(
                json.loads((output.parent / row["certificate"]).read_text())
            )
            verify(certificate)
            if certificate.prime != row["prime"]:
                raise ValueError("certificate prime differs from trial")
    done = {(row["prime"], row["seed"]) for row in records}
    with output.open("a") as stream:
        for prime in config["primes"]:
            for seed in config["seeds"]:
                if (prime, seed) in done:
                    continue
                row = {
                    "schema": 1,
                    "prime": prime,
                    "seed": seed,
                    "half_word_length": half_word_length(prime),
                    "encoding": config["encoding"],
                    "max_samples": config["max_samples"],
                    "timeout_seconds": config["timeout_seconds"],
                    "config_sha256": fingerprint,
                    "code_revision": revision,
                }
                try:
                    result = search(
                        Champ(prime, config["encoding"]),
                        seed=seed,
                        max_samples=config["max_samples"],
                        timeout_seconds=config["timeout_seconds"],
                    )
                    row.update(
                        status=result.status,
                        unique_samples=result.unique_samples,
                        duplicate_draws=result.duplicate_draws,
                        stored_records=result.stored_records,
                        elapsed_seconds=result.elapsed_seconds,
                        certificate=None,
                    )
                    if result.certificate:
                        relative = (
                            Path(output.stem + "-certificates")
                            / f"p{prime}-s{seed}.json"
                        )
                        target = output.parent / relative
                        target.parent.mkdir(parents=True, exist_ok=True)
                        temporary = target.with_suffix(".tmp")
                        temporary.write_text(
                            json.dumps(result.certificate.to_dict(), indent=2) + "\n"
                        )
                        temporary.replace(target)
                        row["certificate"] = relative.as_posix()
                except Exception as error:
                    # Keep failure evidence. KeyboardInterrupt still stops collection.
                    row.update(
                        status="error",
                        error=f"{type(error).__name__}: {error}",
                        unique_samples=None,
                        duplicate_draws=None,
                        stored_records=None,
                        elapsed_seconds=None,
                        certificate=None,
                    )
                stream.write(json.dumps(row, sort_keys=True) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
                records.append(row)
            count = sum(r["prime"] == prime for r in records)
            print(
                f"p={prime}: {count} trials recorded",
                flush=True,
            )
    return {
        "records": len(records),
        "outcomes": dict(Counter(r["status"] for r in records)),
    }


def _quantiles(values: list[float]) -> dict | None:
    if not values:
        return None
    ordered = sorted(values)

    def percentile(fraction):
        position = (len(ordered) - 1) * fraction
        low = math.floor(position)
        high = math.ceil(position)
        return ordered[low] + (ordered[high] - ordered[low]) * (position - low)

    return {"q25": percentile(0.25), "median": percentile(0.5), "q75": percentile(0.75)}


def summarize(records: list[dict]) -> list[dict]:
    summary = []
    for prime in sorted({row["prime"] for row in records}):
        rows = [row for row in records if row["prime"] == prime]
        complete = [row for row in rows if row["status"] == "complete"]
        summary.append(
            {
                "prime": prime,
                "trials": len(rows),
                "outcomes": dict(Counter(row["status"] for row in rows)),
                "success_only_samples": _quantiles(
                    [r["unique_samples"] for r in complete]
                ),
                "success_only_seconds": _quantiles(
                    [r["elapsed_seconds"] for r in complete]
                ),
                "success_only_samples_over_sqrt_p": _quantiles(
                    [r["unique_samples"] / math.sqrt(prime) for r in complete]
                ),
                "success_only_stored_records": _quantiles(
                    [r["stored_records"] for r in complete]
                ),
                "exhausted_samples": [
                    r["unique_samples"] for r in rows if r["status"] == "exhausted"
                ],
                "errors": [r["error"] for r in rows if r["status"] == "error"],
            }
        )
    return summary


def plot_results(source: Path, output: Path | None = None) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    summary = summarize(read_records(source))
    target = output or timestamped_run_path(source.parent, source.stem + "-analysis")
    target.mkdir(parents=True, exist_ok=False)
    (target / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    for metric, ylabel, name in [
        ("success_only_samples", "Unique palindrome samples", "samples"),
        ("success_only_seconds", "Elapsed seconds (includes verification)", "runtime"),
    ]:
        figure, axis = plt.subplots(figsize=(7, 4.2), layout="constrained")
        valid = [row for row in summary if row[metric]]
        if valid:
            x = [r["prime"] for r in valid]
            median = [r[metric]["median"] for r in valid]
            trial_counts = {row["trials"] for row in valid}
            trial_label = (
                f"{next(iter(trial_counts))} trials per prime"
                if len(trial_counts) == 1
                else "trial counts vary by prime"
            )
            axis.errorbar(
                x,
                median,
                yerr=[
                    [r[metric]["median"] - r[metric]["q25"] for r in valid],
                    [r[metric]["q75"] - r[metric]["median"] for r in valid],
                ],
                fmt="o-" if len(valid) > 2 else "o",
                capsize=4,
                label=f"Median and middle 50% ({trial_label})",
            )
            if name == "samples":
                axis.plot(
                    x,
                    [math.sqrt(p) for p in x],
                    "--",
                    label="sqrt(p) reference (not a prediction)",
                )
            axis.set_xscale("log", base=2)
            axis.set_xticks(x, [rf"$2^{{{math.log2(prime):.2f}}}$" for prime in x])
            axis.set_yscale("log")
            axis.legend(fontsize=8)
        title = (
            "Samples to first verified collision"
            if name == "samples"
            else "Time to first verified collision"
        )
        axis.set(
            xlabel="Prime p (approximate powers of 2)",
            ylabel=ylabel,
            title=title,
        )
        axis.grid(alpha=0.2)
        figure.savefig(target / f"{name}.png", dpi=180)
        plt.close(figure)
    return target
