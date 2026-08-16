from simupilot.optimizer import OptimizationConfig, run_optimization


def test_optimization_reduces_overshoot_under_target():
    result = run_optimization(OptimizationConfig(iterations=5), verbose=False)
    telemetry = result["final_telemetry"]

    assert telemetry["stable"] is True
    assert telemetry["overshoot_percent"] < 5.0
    assert telemetry["final_value"] > 0.95
    assert len(result["history"]) == 5
