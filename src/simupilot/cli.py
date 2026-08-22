"""Command-line interface for SimuPilot."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from simupilot.benchmark import benchmark_to_json, run_benchmark
from simupilot.models import PIDGains
from simupilot.optimizer import OptimizationConfig, run_optimization
from simupilot.plants import available_plants
from simupilot.reporting import DEFAULT_REPORT_PATH, write_html_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="simupilot",
        description="Run the SimuPilot PID auto-tuning MVP.",
    )
    parser.add_argument("--iterations", type=int, default=5, help="Optimization rounds.")
    parser.add_argument(
        "--plant",
        choices=available_plants(),
        default="mass_spring_damper",
        help="Plant model to optimize.",
    )
    parser.add_argument("--p", type=float, default=28.0, help="Initial P gain.")
    parser.add_argument("--i", type=float, default=8.0, help="Initial I gain.")
    parser.add_argument("--d", type=float, default=0.2, help="Initial D gain.")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print only the final optimization result as JSON.",
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help="Generate a self-contained HTML report.",
    )
    parser.add_argument(
        "--report-path",
        type=Path,
        default=DEFAULT_REPORT_PATH,
        help=f"HTML report output path. Default: {DEFAULT_REPORT_PATH}",
    )
    return parser


def build_benchmark_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="simupilot benchmark",
        description="Benchmark the tuning loop across built-in plants.",
    )
    parser.add_argument("--iterations", type=int, default=5, help="Optimization rounds per plant.")
    parser.add_argument(
        "--plants",
        nargs="+",
        default=["all"],
        help="Plant names to benchmark, or 'all'.",
    )
    parser.add_argument("--json", action="store_true", help="Print benchmark JSON.")
    return parser


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "benchmark":
        args = build_benchmark_parser().parse_args(sys.argv[2:])
        plant_names = None if args.plants == ["all"] else args.plants
        result = run_benchmark(
            plant_names=plant_names,
            iterations=args.iterations,
            verbose=not args.json,
        )
        if args.json:
            print(benchmark_to_json(result))
        return

    args = build_parser().parse_args()
    config = OptimizationConfig(
        iterations=args.iterations,
        plant_name=args.plant,
        initial_gains=PIDGains(args.p, args.i, args.d),
    )
    result = run_optimization(config=config, verbose=not args.json)

    if args.report:
        report_path = write_html_report(result, args.report_path)
        result["report_path"] = str(report_path)
        if not args.json:
            print(f"\nHTML report written to: {report_path}")

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
