from simupilot.benchmark import run_benchmark


def test_run_benchmark_returns_one_result_per_requested_plant():
    result = run_benchmark(
        plant_names=["mass_spring_damper", "thermal"],
        iterations=2,
        verbose=False,
    )

    assert result["iterations"] == 2
    assert [run["plant"] for run in result["runs"]] == ["mass_spring_damper", "thermal"]
    assert all("score" in run for run in result["runs"])
