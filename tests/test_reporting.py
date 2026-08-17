from simupilot.optimizer import OptimizationConfig, run_optimization
from simupilot.reporting import render_html_report, write_html_report


def test_render_html_report_contains_key_sections():
    result = run_optimization(OptimizationConfig(iterations=2), verbose=False)

    html = render_html_report(result)

    assert "SimuPilot Optimization Report" in html
    assert "Final Response" in html
    assert "Iteration Summary" in html
    assert "Iteration 1 waveform" in html


def test_write_html_report_creates_parent_directories(tmp_path):
    result = run_optimization(OptimizationConfig(iterations=1), verbose=False)
    report_path = tmp_path / "reports" / "simupilot_report.html"

    written_path = write_html_report(result, report_path)

    assert written_path == report_path
    assert report_path.exists()
    assert "Final Overshoot" in report_path.read_text(encoding="utf-8")
