from __future__ import annotations

from pathlib import Path

from launchcontrol.scenario import load_scenario
from launchcontrol.simulation import run_simulation


def main() -> None:
    scenario_path = Path("scenarios/simple-training-range.json")
    replay_path = Path("replay/last-run.json")

    scenario = load_scenario(scenario_path)
    events, vehicle_states = run_simulation(scenario, replay_path)

    print(f"Scenario: {scenario.name}")
    print(f"Replay written to: {replay_path}")
    print(f"Events: {len(events)}")
    print(f"Vehicle states: {len(vehicle_states)}")
    print()
    print("Last replay events:")

    for event in events[-8:]:
        print(f"{event.t:06.2f} | {event.layer} | {event.event} | {event.detail}")


if __name__ == "__main__":
    main()
