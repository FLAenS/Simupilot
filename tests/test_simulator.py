from simupilot.simulator import calculate_rising_time, run_simulation


def test_run_simulation_returns_expected_telemetry_shape():
    result = run_simulation(24.0752, 4.3272, 7.3967)

    assert len(result["waveform"]) == 100
    assert result["stable"] is True
    assert result["overshoot_percent"] < 5.0
    assert result["rising_time"] is not None
    assert 0.9 <= result["final_value"] <= 1.1


def test_calculate_rising_time_returns_none_when_threshold_is_not_reached():
    assert calculate_rising_time([0.1, 0.2, 0.3]) is None
