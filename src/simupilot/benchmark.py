"""Benchmark helpers for comparing SimuPilot across built-in plants."""

from __future__ import annotations

import json
from typing import Any

from simupilot.metrics import evaluate_performance
from simupilot.optimizer import OptimizationConfig, run_optimization
from simupilot.plants import available_plants


def run_benchmark(
    plant_names: list[str] | None = None,
    iterations: int = 5,
    verbose: bool = True,
) -> dict[str, Any]:
    plants = plant_names or available_plants()
    runs = []

    for plant_name in plants:
        result = run_optimization(
            OptimizationConfig(iterations=iterations, plant_name=plant_name),
            verbose=False,
        )
        score = evaluate_performance(result["final_telemetry"]).to_dict()
        runs.append(
            {
                "plant": plant_name,
                "final_gains": result["final_gains"],
                "final_telemetry": result["final_telemetry"],
                "score": score,
            }
        )

    benchmark = {"iterations": iterations, "runs": runs}

    if verbose:
        print_benchmark_table(benchmark)

    return benchmark


def print_benchmark_table(benchmark: dict[str, Any]) -> None:
    print("SimuPilot benchmark")
    print(f"Iterations per plant: {benchmark['iterations']}")
    print(
        f"{'Plant':<20} {'Score':>10} {'Overshoot':>12} {'Rise':>8} "
        f"{'Final':>8} {'P':>8} {'I':>8} {'D':>8}"
    )
    print("-" * 96)

    for run in sorted(benchmark["runs"], key=lambda item: item["score"]["score"]):
        telemetry = run["final_telemetry"]
        gains = run["final_gains"]
        rise = telemetry["rising_time"] if telemetry["rising_time"] is not None else "n/a"
        print(
            f"{run['plant']:<20} "
            f"{run['score']['score']:>10.4f} "
            f"{telemetry['overshoot_percent']:>11.3f}% "
            f"{str(rise):>8} "
            f"{telemetry['final_value']:>8.4f} "
            f"{gains['p']:>8.3f} "
            f"{gains['i']:>8.3f} "
            f"{gains['d']:>8.3f}"
        )


def benchmark_to_json(benchmark: dict[str, Any]) -> str:
    return json.dumps(benchmark, ensure_ascii=False, indent=2)
