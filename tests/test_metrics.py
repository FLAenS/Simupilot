from simupilot.metrics import evaluate_performance
from simupilot.simulator import run_simulation


def test_evaluate_performance_returns_lower_score_for_tuned_response():
    bad = run_simulation(28.0, 8.0, 0.2)
    good = run_simulation(24.0752, 4.3272, 7.3967)

    assert evaluate_performance(good).score < evaluate_performance(bad).score


def test_evaluate_performance_penalizes_unstable_response():
    score = evaluate_performance(
        {
            "plant": "test",
            "waveform": [0.0, 2000.0],
            "overshoot_percent": 1000.0,
            "rising_time": None,
            "final_value": 2000.0,
            "stable": False,
        }
    )

    assert score.stability_penalty == 100.0
    assert score.score > 100.0
