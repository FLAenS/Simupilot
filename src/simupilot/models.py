"""Shared typed data models."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class PIDGains:
    """PID controller gains."""

    p: float
    i: float
    d: float

    def to_dict(self) -> dict[str, float]:
        return asdict(self)


@dataclass(frozen=True)
class SimulationResult:
    """Closed-loop simulation telemetry."""

    plant: str
    waveform: list[float]
    overshoot_percent: float
    rising_time: float | None
    final_value: float
    stable: bool

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


@dataclass(frozen=True)
class ToolResult:
    """Result returned by a safety-gated agent tool."""

    ok: bool
    message: str
    gains: PIDGains | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "message": self.message,
            "gains": self.gains.to_dict() if self.gains else None,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


@dataclass(frozen=True)
class AgentAction:
    """Structured tool-calling-style action proposed by the tuning agent."""

    reasoning: str
    observed_trend: str
    tool_name: str
    arguments: PIDGains

    def to_tool_call(self) -> dict[str, Any]:
        return {
            "name": self.tool_name,
            "arguments": {
                "P": self.arguments.p,
                "I": self.arguments.i,
                "D": self.arguments.d,
            },
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "reasoning": self.reasoning,
            "observed_trend": self.observed_trend,
            "tool_call": self.to_tool_call(),
        }
