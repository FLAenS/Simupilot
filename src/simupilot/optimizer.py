"""Closed-loop optimization orchestration."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from simupilot.agent import ControlTuningAgent
from simupilot.config import DEFAULT_INITIAL_GAINS
from simupilot.metrics import evaluate_performance
from simupilot.models import AgentAction, PIDGains, ToolResult
from simupilot.plants import MassSpringDamperPlant
from simupilot.simulator import run_simulation
from simupilot.tools import update_system_matrix_safely


@dataclass(frozen=True)
class OptimizationConfig:
    iterations: int = 5
    plant_name: str = MassSpringDamperPlant.name
    initial_gains: PIDGains = field(
        default_factory=lambda: PIDGains(**DEFAULT_INITIAL_GAINS)
    )


def run_optimization(
    config: OptimizationConfig | None = None,
    agent: ControlTuningAgent | None = None,
    verbose: bool = True,
) -> dict[str, Any]:
    config = config or OptimizationConfig()
    agent = agent or ControlTuningAgent()

    gains = config.initial_gains
    telemetry = run_simulation(gains.p, gains.i, gains.d, plant_name=config.plant_name)
    history: list[dict[str, Any]] = []

    if verbose:
        print("SimuPilot MVP - AI-driven PID auto-tuning")
        print(f"Plant: {config.plant_name}")
        print("Goal: overshoot < 5%, rising time as short as possible.")
        print(
            "Initial telemetry: "
            + json.dumps(
                {
                    key: telemetry[key]
                    for key in [
                        "overshoot_percent",
                        "rising_time",
                        "final_value",
                        "stable",
                    ]
                },
                ensure_ascii=False,
            )
        )

    for iteration in range(1, config.iterations + 1):
        _prompt_that_could_go_to_llm = agent.build_prompt(gains, telemetry)
        action = agent.decide_next_action(gains, telemetry, iteration)
        tool_result = update_system_matrix_safely(
            action.arguments.p,
            action.arguments.i,
            action.arguments.d,
            plant_name=config.plant_name,
        )

        if tool_result.ok and tool_result.gains:
            gains = tool_result.gains
            telemetry = run_simulation(gains.p, gains.i, gains.d, plant_name=config.plant_name)

        performance = evaluate_performance(telemetry).to_dict()

        history_item = {
            "iteration": iteration,
            "plant": config.plant_name,
            "gains": gains.to_dict(),
            "agent_action": action.to_dict(),
            "tool_result": tool_result.to_dict(),
            "telemetry": telemetry,
            "performance": performance,
        }
        history.append(history_item)

        if verbose:
            print_iteration(iteration, gains, action, tool_result, telemetry, performance)

    if verbose:
        print(f"\n{'=' * 72}")
        print("Final JSON telemetry:")
        print(json.dumps(telemetry, ensure_ascii=False, indent=2))

    return {
        "final_gains": gains.to_dict(),
        "final_telemetry": telemetry,
        "final_performance": evaluate_performance(telemetry).to_dict(),
        "plant": config.plant_name,
        "history": history,
    }


def print_iteration(
    iteration: int,
    current_gains: PIDGains,
    agent_action: AgentAction,
    tool_result: ToolResult,
    telemetry: dict[str, Any],
    performance: dict[str, float] | None = None,
) -> None:
    args = agent_action.to_tool_call()["arguments"]
    print(f"\n{'=' * 72}")
    print(f"Iteration {iteration}")
    print(
        "Current PID: "
        f"P={current_gains.p:.4f}, I={current_gains.i:.4f}, D={current_gains.d:.4f}"
    )
    print(f"AI Reasoning: {agent_action.reasoning}")
    print(f"Waveform Trend: {agent_action.observed_trend}")
    print(
        "Tool Call: "
        f"update_system_matrix_safely(P={args['P']}, I={args['I']}, D={args['D']})"
    )
    print(f"Tool Result: {tool_result.message}")
    print(
        "Simulation Result: "
        f"Overshoot={telemetry['overshoot_percent']:.3f}%, "
        f"RisingTime={telemetry['rising_time']}, "
        f"Final={telemetry['final_value']:.4f}, "
        f"Stable={telemetry['stable']}"
    )
    if performance:
        print(f"Performance Score: {performance['score']:.4f} (lower is better)")
    print(f"Waveform Sample: {telemetry['waveform'][:8]} ... {telemetry['waveform'][-8:]}")
