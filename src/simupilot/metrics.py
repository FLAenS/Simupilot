"""Performance scoring for closed-loop simulation telemetry."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Any

from simupilot.config import SETPOINT


@dataclass(frozen=True)
class PerformanceScore:
    """Multi-objective control-performance score. Lower is better."""

    score: float
    overshoot_penalty: float
    rising_time_penalty: float
    steady_state_error_penalty: float
    stability_penalty: float
    oscillation_penalty: float

    def to_dict(self) -> dict[str, float]:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


def evaluate_performance(telemetry: dict[str, Any]) -> PerformanceScore:
    """Convert simulation telemetry into a scalar objective and components."""

    waveform = telemetry["waveform"]
    overshoot = float(telemetry["overshoot_percent"])
    rising_time = telemetry["rising_time"]
    final_value = float(telemetry["final_value"])
    stable = bool(telemetry["stable"])

    overshoot_penalty = max(0.0, overshoot - 5.0) * 2.0 + overshoot * 0.04
    rising_time_penalty = 12.0 if rising_time is None else float(rising_time) * 1.5
    steady_state_error_penalty = abs(SETPOINT - final_value) * 12.0
    stability_penalty = 100.0 if not stable else 0.0
    oscillation_penalty = _tail_oscillation_penalty(waveform)

    total = (
        overshoot_penalty
        + rising_time_penalty
        + steady_state_error_penalty
        + stability_penalty
        + oscillation_penalty
    )

    return PerformanceScore(
        score=round(total, 4),
        overshoot_penalty=round(overshoot_penalty, 4),
        rising_time_penalty=round(rising_time_penalty, 4),
        steady_state_error_penalty=round(steady_state_error_penalty, 4),
        stability_penalty=round(stability_penalty, 4),
        oscillation_penalty=round(oscillation_penalty, 4),
    )


def _tail_oscillation_penalty(waveform: list[float]) -> float:
    if len(waveform) < 10:
        return 0.0

    tail = waveform[-10:]
    tail_span = max(tail) - min(tail)
    return tail_span * 3.0
