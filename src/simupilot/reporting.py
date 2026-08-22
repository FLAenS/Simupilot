"""Self-contained HTML reporting for SimuPilot optimization runs."""

from __future__ import annotations

from datetime import datetime
from html import escape
from pathlib import Path
from typing import Any

from simupilot.config import SETPOINT


DEFAULT_REPORT_PATH = Path("reports") / "simupilot_report.html"


def write_html_report(result: dict[str, Any], output_path: str | Path) -> Path:
    """Write an optimization result as a self-contained HTML report."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_html_report(result), encoding="utf-8")
    return path


def render_html_report(result: dict[str, Any]) -> str:
    history = result["history"]
    final_telemetry = result["final_telemetry"]
    final_performance = result.get("final_performance")
    final_gains = result["final_gains"]
    plant = result.get("plant", final_telemetry.get("plant", "unknown"))
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    rows = "\n".join(_render_iteration_row(item) for item in history)
    cards = "\n".join(_render_iteration_card(item) for item in history)
    final_chart = render_waveform_svg(final_telemetry["waveform"], title="Final waveform")
    score_metric = _metric("Score", f"{final_performance['score']:.4f}") if final_performance else ""

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>SimuPilot Optimization Report</title>
  <style>
    :root {{
      color-scheme: light;
      --bg: #f7f8fb;
      --panel: #ffffff;
      --ink: #18202b;
      --muted: #657083;
      --line: #d9dee8;
      --accent: #1769aa;
      --accent-2: #2d8a5f;
      --warn: #b85c00;
      --shadow: 0 10px 28px rgba(28, 36, 52, 0.08);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font: 14px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }}
    header {{
      background: #111827;
      color: #fff;
      padding: 28px 32px;
    }}
    main {{
      max-width: 1180px;
      margin: 0 auto;
      padding: 28px 20px 44px;
    }}
    h1, h2, h3 {{ margin: 0; letter-spacing: 0; }}
    h1 {{ font-size: 30px; line-height: 1.15; }}
    h2 {{ font-size: 20px; margin-bottom: 14px; }}
    h3 {{ font-size: 16px; margin-bottom: 8px; }}
    p {{ margin: 6px 0 0; color: var(--muted); }}
    .meta {{ color: #cbd5e1; margin-top: 8px; }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 14px;
      margin-bottom: 22px;
    }}
    .metric, section, .iteration {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: var(--shadow);
    }}
    .metric {{ padding: 16px; }}
    .metric span {{
      display: block;
      color: var(--muted);
      font-size: 12px;
      text-transform: uppercase;
    }}
    .metric strong {{
      display: block;
      margin-top: 6px;
      font-size: 24px;
      line-height: 1.2;
    }}
    section {{ padding: 18px; margin-bottom: 22px; }}
    .table-wrap {{ overflow-x: auto; }}
    table {{ border-collapse: collapse; width: 100%; min-width: 760px; }}
    th, td {{
      border-bottom: 1px solid var(--line);
      padding: 10px 9px;
      text-align: left;
      vertical-align: top;
    }}
    th {{
      color: var(--muted);
      font-size: 12px;
      text-transform: uppercase;
      background: #fbfcfe;
    }}
    tr:last-child td {{ border-bottom: 0; }}
    code {{
      background: #eef2f7;
      border-radius: 4px;
      padding: 2px 5px;
      font-family: "SFMono-Regular", Consolas, monospace;
      font-size: 12px;
    }}
    .chart svg {{ width: 100%; height: auto; display: block; }}
    .iterations {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
    }}
    .iteration {{ padding: 16px; box-shadow: none; }}
    .reasoning {{ color: var(--muted); min-height: 64px; }}
    .status-ok {{ color: var(--accent-2); font-weight: 700; }}
    .status-warn {{ color: var(--warn); font-weight: 700; }}
    @media (max-width: 860px) {{
      .grid, .iterations {{ grid-template-columns: 1fr; }}
      header {{ padding: 24px 20px; }}
    }}
  </style>
</head>
<body>
  <header>
    <h1>SimuPilot Optimization Report</h1>
    <p class="meta">Generated at {escape(generated_at)}. Plant: {escape(plant)}. Goal: overshoot below 5% with short rising time.</p>
  </header>
  <main>
    <div class="grid">
      {_metric("Final Overshoot", f"{final_telemetry['overshoot_percent']:.3f}%")}
      {_metric("Rising Time", _format_optional(final_telemetry["rising_time"], "s"))}
      {_metric("Final Value", f"{final_telemetry['final_value']:.5f}")}
      {_metric("Final PID", _format_gains(final_gains))}
      {score_metric}
    </div>

    <section>
      <h2>Final Response</h2>
      <div class="chart">{final_chart}</div>
    </section>

    <section>
      <h2>Iteration Summary</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Iteration</th>
              <th>P</th>
              <th>I</th>
              <th>D</th>
              <th>Overshoot</th>
              <th>Rising Time</th>
              <th>Final</th>
              <th>Score</th>
              <th>Tool</th>
            </tr>
          </thead>
          <tbody>
            {rows}
          </tbody>
        </table>
      </div>
    </section>

    <section>
      <h2>Agent Reasoning and Waveforms</h2>
      <div class="iterations">
        {cards}
      </div>
    </section>
  </main>
</body>
</html>
"""


def render_waveform_svg(waveform: list[float], title: str, width: int = 760, height: int = 260) -> str:
    """Render a waveform as inline SVG with a setpoint reference line."""

    if not waveform:
        return "<svg role=\"img\"></svg>"

    margin_left = 42
    margin_right = 16
    margin_top = 24
    margin_bottom = 34
    plot_width = width - margin_left - margin_right
    plot_height = height - margin_top - margin_bottom

    ymin = min(min(waveform), 0.0, SETPOINT)
    ymax = max(max(waveform), SETPOINT)
    padding = max((ymax - ymin) * 0.12, 0.08)
    ymin -= padding
    ymax += padding

    def x_at(index: int) -> float:
        if len(waveform) == 1:
            return margin_left + plot_width / 2
        return margin_left + (index / (len(waveform) - 1)) * plot_width

    def y_at(value: float) -> float:
        return margin_top + (ymax - value) / (ymax - ymin) * plot_height

    points = " ".join(
        f"{x_at(index):.2f},{y_at(value):.2f}" for index, value in enumerate(waveform)
    )
    setpoint_y = y_at(SETPOINT)
    zero_y = y_at(0.0)
    max_y = y_at(max(waveform))

    return f"""
<svg viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">
  <rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>
  <text x="{margin_left}" y="16" fill="#18202b" font-size="13" font-weight="700">{escape(title)}</text>
  <line x1="{margin_left}" y1="{zero_y:.2f}" x2="{width - margin_right}" y2="{zero_y:.2f}" stroke="#edf0f5"/>
  <line x1="{margin_left}" y1="{setpoint_y:.2f}" x2="{width - margin_right}" y2="{setpoint_y:.2f}" stroke="#2d8a5f" stroke-dasharray="5 5"/>
  <text x="{width - margin_right - 82}" y="{setpoint_y - 7:.2f}" fill="#2d8a5f" font-size="11">setpoint 1.0</text>
  <polyline fill="none" stroke="#1769aa" stroke-width="2.5" points="{points}"/>
  <circle cx="{x_at(waveform.index(max(waveform))):.2f}" cy="{max_y:.2f}" r="3.5" fill="#b85c00"/>
  <line x1="{margin_left}" y1="{margin_top}" x2="{margin_left}" y2="{height - margin_bottom}" stroke="#cfd6e3"/>
  <line x1="{margin_left}" y1="{height - margin_bottom}" x2="{width - margin_right}" y2="{height - margin_bottom}" stroke="#cfd6e3"/>
  <text x="4" y="{y_at(ymax - padding):.2f}" fill="#657083" font-size="11">{ymax - padding:.2f}</text>
  <text x="4" y="{y_at(ymin + padding):.2f}" fill="#657083" font-size="11">{ymin + padding:.2f}</text>
  <text x="{margin_left}" y="{height - 10}" fill="#657083" font-size="11">step 0</text>
  <text x="{width - margin_right - 48}" y="{height - 10}" fill="#657083" font-size="11">step {len(waveform) - 1}</text>
</svg>
"""


def _render_iteration_row(item: dict[str, Any]) -> str:
    gains = item["gains"]
    telemetry = item["telemetry"]
    performance = item.get("performance")
    tool_result = item["tool_result"]
    status_class = "status-ok" if tool_result["ok"] else "status-warn"
    status = "accepted" if tool_result["ok"] else "rejected"
    return f"""
<tr>
  <td>{item['iteration']}</td>
  <td>{gains['p']:.4f}</td>
  <td>{gains['i']:.4f}</td>
  <td>{gains['d']:.4f}</td>
  <td>{telemetry['overshoot_percent']:.3f}%</td>
  <td>{_format_optional(telemetry['rising_time'], 's')}</td>
  <td>{telemetry['final_value']:.5f}</td>
  <td>{performance['score']:.4f}</td>
  <td><span class="{status_class}">{status}</span></td>
</tr>
"""


def _render_iteration_card(item: dict[str, Any]) -> str:
    telemetry = item["telemetry"]
    action = item["agent_action"]
    chart = render_waveform_svg(
        telemetry["waveform"],
        title=f"Iteration {item['iteration']} waveform",
        width=640,
        height=220,
    )
    return f"""
<article class="iteration">
  <h3>Iteration {item['iteration']}</h3>
  <p class="reasoning">{escape(action['reasoning'])}</p>
  <p><code>{escape(action['observed_trend'])}</code></p>
  <div class="chart">{chart}</div>
</article>
"""


def _metric(label: str, value: str) -> str:
    return f"""<div class="metric"><span>{escape(label)}</span><strong>{escape(value)}</strong></div>"""


def _format_optional(value: Any, suffix: str = "") -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.3f}{suffix}"
    return f"{value}{suffix}"


def _format_gains(gains: dict[str, float]) -> str:
    return f"P {gains['p']:.2f} / I {gains['i']:.2f} / D {gains['d']:.2f}"
