"""CLI orchestration; mathematical modules return data rather than writing it."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .attack import search
from .champ import Champ
from .verify import Certificate, verify


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    demo = sub.add_parser("demo", help="find a reduced-prime collision")
    demo.add_argument("--prime", type=int, default=101)
    demo.add_argument("--seed", type=int, default=0)
    demo.add_argument("--encoding", choices=["little", "big"], default="little")
    demo.add_argument("--max-samples", type=int, default=10000)
    demo.add_argument("--timeout", type=float, default=10)
    demo.add_argument("--output", type=Path)
    replay = sub.add_parser("verify", help="independently replay a certificate")
    replay.add_argument("certificate", type=Path)
    benchmark = sub.add_parser("benchmark", help="run or resume a seeded campaign")
    benchmark.add_argument("--config", type=Path, required=True)
    benchmark.add_argument("--output", type=Path)
    benchmark.add_argument("--allow-dirty", action="store_true", help="pilot only")
    plot = sub.add_parser("plot", help="summarize raw trials and generate figures")
    plot.add_argument("--input", type=Path, required=True)
    plot.add_argument("--output", type=Path, help="new directory for figures")
    args = parser.parse_args()
    try:
        if args.command == "demo":
            result = search(
                Champ(args.prime, args.encoding),
                seed=args.seed,
                max_samples=args.max_samples,
                timeout_seconds=args.timeout,
            )
            output = asdict(result)
            output["certificate"] = (
                result.certificate.to_dict() if result.certificate else None
            )
            if args.output and result.certificate:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(
                    json.dumps(result.certificate.to_dict(), indent=2) + "\n"
                )
            print(json.dumps(output, indent=2))
            return 0 if result.certificate else 2
        if args.command == "benchmark":
            from .experiments import run_campaign, timestamped_run_path

            output = args.output or timestamped_run_path(
                Path("results"), args.config.stem + ".jsonl"
            )
            result = run_campaign(args.config, output, allow_dirty=args.allow_dirty)
            print(json.dumps({"output": str(output), **result}, indent=2))
            return 1 if result["outcomes"].get("error", 0) else 0
        if args.command == "plot":
            from .experiments import plot_results

            print(plot_results(args.input, args.output))
            return 0
        certificate = Certificate.from_dict(json.loads(args.certificate.read_text()))
        print(json.dumps(asdict(verify(certificate)), indent=2))
        return 0
    except (ValueError, OSError) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
