"""Safety-gated tools callable by the tuning agent."""

from __future__ import annotations

import math

from simupilot.models import PIDGains, ToolResult
from simupilot.simulator import run_simulation

SAFE_GAIN_BOUNDS = {"P": 80.0, "I": 25.0, "D": 25.0}
MAX_SAFE_OUTPUT_MAGNITUDE = 20.0


def update_system_matrix_safely(
    P: float,
    I: float,
    D: float,
    plant_name: str = "mass_spring_damper",
) -> ToolResult:
    """
    Validate proposed controller gains before applying them.

    The name intentionally mirrors a production control-system tool where an
    agent might update a controller matrix. This MVP uses the safety gate to
    inject PID gains.
    """

    raw_values = {"P": P, "I": I, "D": D}
    try:
        gains = PIDGains(float(P), float(I), float(D))
    except (TypeError, ValueError):
        return ToolResult(False, f"Rejected: non-numeric PID values: {raw_values}")

    values = {"P": gains.p, "I": gains.i, "D": gains.d}
    for name, value in values.items():
        if not math.isfinite(value):
            return ToolResult(False, f"Rejected: {name} is NaN or infinite.")
        if value < 0:
            return ToolResult(False, f"Rejected: {name} is negative ({value}).")

    for name, upper_bound in SAFE_GAIN_BOUNDS.items():
        if values[name] > upper_bound:
            return ToolResult(
                False,
                f"Rejected: {name}={values[name]:.3f} exceeds safe bound {upper_bound}.",
            )

    quick_probe = run_simulation(gains.p, gains.i, gains.d, plant_name=plant_name)
    if (
        not quick_probe["stable"]
        or max(abs(y) for y in quick_probe["waveform"]) > MAX_SAFE_OUTPUT_MAGNITUDE
    ):
        return ToolResult(False, "Rejected: quick safety probe predicts divergence.")

    return ToolResult(True, "Accepted: PID gains passed safety checks.", gains)
