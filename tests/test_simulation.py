from pathlib import Path

from launchcontrol.scenario import load_scenario
from launchcontrol.simulation import run_simulation


def test_simulation_creates_replay(tmp_path: Path) -> None:
    scenario = load_scenario("scenarios/simple-training-range.json")
    replay_path = tmp_path / "replay.json"

    events, vehicle_states = run_simulation(scenario, replay_path)

    assert replay_path.exists()
    assert any(event.event == "authorize_simulated_launch" for event in events)
    assert any(event.event == "complete_replay" for event in events)
    assert len(vehicle_states) == 10
