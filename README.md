# SimuPilot

SimuPilot is a pure-Python MVP for an AI-driven control-system auto-tuning loop.
It simulates a second-order mass-spring-damper plant, controls it with PID, and
uses an agent-shaped tuning policy to iteratively reduce overshoot while keeping
rising time short.

The current agent is deterministic and dependency-free, but its prompt and
tool-call structure are designed so a production LLM tool-calling backend can be
plugged in later.

## Features

- Pure standard-library Python implementation
- Second-order physical simulator
- PID controller
- Safety-gated tool: `update_system_matrix_safely(P, I, D)`
- JSON-prompting-style agent core
- CLI optimization loop
- Self-contained HTML optimization report
- Extensible plant abstraction with multiple built-in plant models
- Performance score for comparing tuning quality
- Benchmark command for plant-level comparisons
- Unit tests for simulator, safety checks, and end-to-end optimization

## Project Layout

```text
.
+-- src/simupilot/
|   +-- agent.py        # Agent reasoning and PID tuning policy
|   +-- cli.py          # Command-line entry point
|   +-- config.py       # Simulation constants
|   +-- benchmark.py    # Benchmark orchestration
|   +-- metrics.py      # Performance scoring
|   +-- models.py       # Typed dataclasses
|   +-- optimizer.py    # Closed-loop orchestration
|   +-- plants.py       # Plant abstractions and built-ins
|   +-- reporting.py    # HTML report rendering
|   +-- simulator.py    # Plant and PID simulation
|   +-- tools.py        # Safety-gated agent tools
+-- tests/
+-- pyproject.toml
+-- simupilot_mvp.py    # Backward-compatible script entry point
```

## Quick Start

Run directly from the repository:

```bash
PYTHONPATH=src python simupilot_mvp.py
```

On Windows PowerShell:

```powershell
$env:PYTHONPATH = "src"
python .\simupilot_mvp.py
```

Or install in editable mode:

```bash
python -m pip install -e .
simupilot
```

## CLI Examples

```bash
simupilot --iterations 5
simupilot --p 28 --i 8 --d 0.2
simupilot --json
simupilot --report
simupilot --report --report-path reports/run_001.html
simupilot --plant thermal --report
simupilot benchmark --plants all
simupilot benchmark --plants mass_spring_damper thermal --json
```

The report is a self-contained HTML file with final telemetry, PID evolution,
agent reasoning, and SVG waveform plots for each iteration.

## Built-in Plants

SimuPilot currently includes:

- `mass_spring_damper`: second-order mechanical system
- `thermal`: first-order heater model
- `dc_motor`: lightweight motor speed model with electrical and mechanical lag

The simulator depends on the `Plant` protocol in `plants.py`, so new controlled
systems can be added without changing the optimization loop.

## Performance Score

Each optimization run includes a scalar score where lower is better. The score
combines:

- overshoot penalty
- rising-time penalty
- steady-state error penalty
- instability penalty
- tail oscillation penalty

This makes it possible to compare plants, tuning strategies, and future agent
implementations with a consistent objective.

## Safety Model

Before the agent can inject new gains, `update_system_matrix_safely` rejects:

- non-numeric values
- negative gains
- NaN or infinite values
- gains outside conservative safe bounds
- candidates that fail a quick simulation probe

This is deliberately simple, but the boundary is explicit and testable.

## Development

Run tests:

```bash
PYTHONPATH=src python -m pytest
```

No third-party runtime dependencies are required. `pytest` is only needed for
the test suite.
