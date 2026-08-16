"""Command-line interface for SimuPilot."""

from __future__ import annotations

import argparse
import json

from simupilot.models import PIDGains
from simupilot.optimizer import OptimizationConfig, run_optimization


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="simupilot",
        description="Run the SimuPilot PID auto-tuning MVP.",
    )
    parser.add_argument("--iterations", type=int, default=5, help="Optimization rounds.")
    parser.add_argument("--p", type=float, default=28.0, help="Initial P gain.")
    parser.add_argument("--i", type=float, default=8.0, help="Initial I gain.")
    parser.add_argument("--d", type=float, default=0.2, help="Initial D gain.")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print only the final optimization result as JSON.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    config = OptimizationConfig(
        iterations=args.iterations,
        initial_gains=PIDGains(args.p, args.i, args.d),
    )
    result = run_optimization(config=config, verbose=not args.json)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
