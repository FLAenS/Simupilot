"""Physical simulator and PID controller implementation."""

from __future__ import annotations

import math
from dataclasses import asdict
from typing import Any

from simupilot.config import DT, SETPOINT, SIMULATION_STEPS
from simupilot.models import PIDGains, SimulationResult


class SecondOrderPlant:
    """
    Mass-spring-damper plant:

        m*x'' + c*x' + k*x = u

    State:
        x: position / output
        v: velocity
    """

    def __init__(self, mass: float = 1.0, damping: float = 0.22, stiffness: float = 1.0):
        self.mass = mass
        self.damping = damping
        self.stiffness = stiffness
        self.x = 0.0
        self.v = 0.0

    def step(self, control_input: float, dt: float) -> float:
        acceleration = (
            control_input - self.damping * self.v - self.stiffness * self.x
        ) / self.mass
        self.v += acceleration * dt
        self.x += self.v * dt
        return self.x


class PIDController:
    """Basic PID controller with output clamping."""

    def __init__(self, gains: PIDGains, output_limit: float = 50.0):
        self.gains = gains
        self.output_limit = output_limit
        self.integral = 0.0
        self.previous_error = 0.0

    def update(self, setpoint: float, measurement: float, dt: float) -> float:
        error = setpoint - measurement
        self.integral += error * dt
        derivative = (error - self.previous_error) / dt
        self.previous_error = error

        raw = (
            self.gains.p * error
            + self.gains.i * self.integral
            + self.gains.d * derivative
        )
        return clamp(raw, -self.output_limit, self.output_limit)


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def run_simulation(P: float, I: float, D: float) -> dict[str, Any]:
    """
    Run a 100-step closed-loop simulation and return JSON-friendly telemetry.

    Overshoot is measured relative to the unit setpoint. Rising time is the
    first timestamp where output reaches 90% of the setpoint.
    """

    result = simulate(PIDGains(float(P), float(I), float(D)))
    return asdict(result)


def simulate(gains: PIDGains) -> SimulationResult:
    plant = SecondOrderPlant()
    controller = PIDController(gains)
    waveform: list[float] = []

    stable = True
    for _ in range(SIMULATION_STEPS):
        control = controller.update(SETPOINT, plant.x, DT)
        y = plant.step(control, DT)
        waveform.append(round(y, 5))

        if not math.isfinite(y) or abs(y) > 1_000:
            stable = False
            break

    max_output = max(waveform) if waveform else 0.0
    overshoot = max(0.0, (max_output - SETPOINT) / SETPOINT * 100.0)

    return SimulationResult(
        waveform=waveform,
        overshoot_percent=round(overshoot, 3),
        rising_time=calculate_rising_time(waveform),
        final_value=round(waveform[-1], 5) if waveform else 0.0,
        stable=stable,
    )


def calculate_rising_time(waveform: list[float]) -> float | None:
    threshold = 0.9 * SETPOINT
    for index, output in enumerate(waveform):
        if output >= threshold:
            return round(index * DT, 3)
    return None


def summarize_waveform(waveform: list[float]) -> str:
    if len(waveform) < 3:
        return "insufficient data"

    peak = max(waveform)
    peak_index = waveform.index(peak)
    final = waveform[-1]
    tail = waveform[-10:] if len(waveform) >= 10 else waveform
    tail_span = max(tail) - min(tail)

    if peak > SETPOINT * 1.2 and tail_span > 0.08:
        shape = "large overshoot with remaining oscillation"
    elif peak > SETPOINT * 1.05:
        shape = "mild overshoot"
    elif final < SETPOINT * 0.9:
        shape = "slow under-reaching response"
    else:
        shape = "well-damped response"

    return f"{shape}; peak={peak:.3f} at step {peak_index}, final={final:.3f}"
