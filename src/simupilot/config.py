"""Runtime constants for the MVP plant and optimization loop."""

SIMULATION_STEPS = 100
DT = 0.05
SETPOINT = 1.0

DEFAULT_INITIAL_GAINS = {
    "p": 28.0,
    "i": 8.0,
    "d": 0.2,
}
