"""Plant abstractions and built-in dynamic systems."""

from __future__ import annotations

from typing import Protocol


class Plant(Protocol):
    """Minimal interface required by the closed-loop simulator."""

    name: str

    @property
    def output(self) -> float:
        """Current measured plant output."""

    def step(self, control_input: float, dt: float) -> float:
        """Advance the plant by one simulation step."""


class MassSpringDamperPlant:
    """
    Second-order mass-spring-damper plant:

        m*x'' + c*x' + k*x = u
    """

    name = "mass_spring_damper"

    def __init__(self, mass: float = 1.0, damping: float = 0.22, stiffness: float = 1.0):
        self.mass = mass
        self.damping = damping
        self.stiffness = stiffness
        self.x = 0.0
        self.v = 0.0

    @property
    def output(self) -> float:
        return self.x

    def step(self, control_input: float, dt: float) -> float:
        acceleration = (
            control_input - self.damping * self.v - self.stiffness * self.x
        ) / self.mass
        self.v += acceleration * dt
        self.x += self.v * dt
        return self.x


class ThermalPlant:
    """
    First-order heater model:

        y' = (ambient + gain*u - y) / tau

    The output starts at ambient-normalized 0 and tracks a unit setpoint.
    """

    name = "thermal"

    def __init__(self, gain: float = 0.9, tau: float = 1.4, ambient: float = 0.0):
        self.gain = gain
        self.tau = tau
        self.ambient = ambient
        self.y = ambient

    @property
    def output(self) -> float:
        return self.y

    def step(self, control_input: float, dt: float) -> float:
        derivative = (self.ambient + self.gain * control_input - self.y) / self.tau
        self.y += derivative * dt
        return self.y


class DCMotorPlant:
    """
    Lightweight DC motor speed model with inertia and electrical lag.

        i'     = (u - R*i - Ke*w) / L
        omega' = (Kt*i - b*w) / J
    """

    name = "dc_motor"

    def __init__(
        self,
        resistance: float = 2.0,
        inductance: float = 0.8,
        back_emf: float = 0.22,
        torque_constant: float = 0.55,
        inertia: float = 1.0,
        friction: float = 0.35,
    ):
        self.resistance = resistance
        self.inductance = inductance
        self.back_emf = back_emf
        self.torque_constant = torque_constant
        self.inertia = inertia
        self.friction = friction
        self.current = 0.0
        self.omega = 0.0

    @property
    def output(self) -> float:
        return self.omega

    def step(self, control_input: float, dt: float) -> float:
        current_dot = (
            control_input - self.resistance * self.current - self.back_emf * self.omega
        ) / self.inductance
        omega_dot = (
            self.torque_constant * self.current - self.friction * self.omega
        ) / self.inertia
        self.current += current_dot * dt
        self.omega += omega_dot * dt
        return self.omega


PLANT_FACTORIES = {
    MassSpringDamperPlant.name: MassSpringDamperPlant,
    ThermalPlant.name: ThermalPlant,
    DCMotorPlant.name: DCMotorPlant,
}


def available_plants() -> list[str]:
    return sorted(PLANT_FACTORIES)


def create_plant(name: str = MassSpringDamperPlant.name) -> Plant:
    try:
        return PLANT_FACTORIES[name]()
    except KeyError as exc:
        options = ", ".join(available_plants())
        raise ValueError(f"Unknown plant '{name}'. Available plants: {options}") from exc
