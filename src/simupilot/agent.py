"""Agent core for PID tuning decisions."""

from __future__ import annotations

import json
import math
from typing import Any

from simupilot.models import AgentAction, PIDGains
from simupilot.simulator import summarize_waveform


class ControlTuningAgent:
    """
    Minimal agent core using pure JSON-prompting semantics.

    In production, build_prompt() can be sent to an LLM with tool-calling. Here
    decide_next_action() is a deterministic local policy so the project runs
    without API keys or network access.
    """

    SYSTEM_PROMPT = (
        "You are a control-system expert. Tune PID gains so overshoot is below "
        "5% while keeping rising time as short as possible. Read telemetry, "
        "explain your reasoning, then call update_system_matrix_safely(P,I,D)."
    )

    def build_prompt(self, gains: PIDGains, telemetry: dict[str, Any]) -> str:
        prompt = {
            "system": self.SYSTEM_PROMPT,
            "current_gains": gains.to_dict(),
            "telemetry": {
                "overshoot_percent": telemetry["overshoot_percent"],
                "rising_time": telemetry["rising_time"],
                "final_value": telemetry["final_value"],
                "stable": telemetry["stable"],
                "trend": summarize_waveform(telemetry["waveform"]),
            },
            "response_schema": {
                "reasoning": "short control-theory explanation",
                "tool_call": {
                    "name": "update_system_matrix_safely",
                    "arguments": {"P": "float", "I": "float", "D": "float"},
                },
            },
        }
        return json.dumps(prompt, ensure_ascii=False, indent=2)

    def decide_next_action(
        self, gains: PIDGains, telemetry: dict[str, Any], iteration: int
    ) -> AgentAction:
        overshoot = telemetry["overshoot_percent"]
        rising_time = telemetry["rising_time"]
        final_value = telemetry["final_value"]
        trend = summarize_waveform(telemetry["waveform"])

        next_p = gains.p
        next_i = gains.i
        next_d = gains.d

        if overshoot > 20.0:
            reasoning = (
                "Overshoot is excessive and the waveform is oscillatory. "
                "Reduce P and I to remove energy, then move D into a stronger "
                "damping band matched to the current proportional gain."
            )
            next_p *= 0.68
            next_i *= 0.55
            next_d = max(next_d * 1.8, math.sqrt(gains.p) * 1.05)
        elif overshoot > 5.0:
            reasoning = (
                "Overshoot is slightly above the 5% target. Keep most of the "
                "tracking authority and add derivative damping."
            )
            next_p *= 0.95
            next_i *= 0.90
            next_d *= 1.15
        elif rising_time is None or final_value < 0.9:
            reasoning = (
                "The response is too slow or cannot reach 90% of setpoint. "
                "Increase P and a small amount of I while keeping D steady."
            )
            next_p *= 1.28
            next_i = max(next_i * 1.10, next_i + 0.03)
            next_d *= 1.02
        else:
            reasoning = (
                "Overshoot satisfies the target. Try a careful speed-up by "
                "raising P slightly and maintaining enough derivative damping."
            )
            next_p *= 1.10
            next_i *= 1.03
            next_d *= 1.05

        if iteration >= 3 and overshoot > 3.0:
            next_i *= 0.85
            reasoning += (
                " Because this is a later iteration, reduce I slightly to avoid "
                "delayed windup."
            )

        return AgentAction(
            reasoning=reasoning,
            observed_trend=trend,
            tool_name="update_system_matrix_safely",
            arguments=PIDGains(
                p=round(next_p, 4),
                i=round(next_i, 4),
                d=round(next_d, 4),
            ),
        )
