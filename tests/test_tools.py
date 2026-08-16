import math

from simupilot.tools import update_system_matrix_safely


def test_tool_rejects_negative_gain():
    result = update_system_matrix_safely(-1.0, 0.0, 0.0)

    assert result.ok is False
    assert "negative" in result.message


def test_tool_rejects_nan_gain():
    result = update_system_matrix_safely(1.0, math.nan, 0.0)

    assert result.ok is False
    assert "NaN" in result.message


def test_tool_accepts_reasonable_gain_candidate():
    result = update_system_matrix_safely(18.088, 3.96, 6.3895)

    assert result.ok is True
    assert result.gains is not None
