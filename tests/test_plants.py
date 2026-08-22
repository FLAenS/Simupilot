from simupilot.plants import available_plants
from simupilot.simulator import run_simulation


def test_all_builtin_plants_can_run_a_closed_loop_simulation():
    for plant_name in available_plants():
        result = run_simulation(18.088, 3.96, 6.3895, plant_name=plant_name)

        assert result["plant"] == plant_name
        assert len(result["waveform"]) == 100
        assert result["stable"] is True
