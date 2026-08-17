"""SimuPilot: AI-agent-shaped PID tuning for simulated control systems."""

from simupilot.agent import ControlTuningAgent
from simupilot.models import AgentAction, PIDGains, SimulationResult, ToolResult
from simupilot.optimizer import OptimizationConfig, run_optimization
from simupilot.reporting import write_html_report
from simupilot.simulator import run_simulation
from simupilot.tools import update_system_matrix_safely

__all__ = [
    "AgentAction",
    "ControlTuningAgent",
    "OptimizationConfig",
    "PIDGains",
    "SimulationResult",
    "ToolResult",
    "run_optimization",
    "run_simulation",
    "update_system_matrix_safely",
    "write_html_report",
]
