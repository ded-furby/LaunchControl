from __future__ import annotations

import argparse
from pathlib import Path

from .scenario import load_scenario
from .simulation import run_simulation


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the educational LaunchControl toy simulator.")
    parser.add_argument(
        "--scenario",
        default="scenarios/simple-training-range.json",
        help="Path to a JSON scenario file.",
    )
    parser.add_argument(
        "--replay",
        default="replay/last-run.json",
        help="Path where replay JSON should be written.",
    )
    args = parser.parse_args()

    scenario = load_scenario(Path(args.scenario))
    events, vehicle_states = run_simulation(scenario, Path(args.replay))

    print(f"Scenario: {scenario.name}")
    print(f"Replay written to: {args.replay}")
    print(f"Events: {len(events)}")
    print(f"Vehicle states: {len(vehicle_states)}")

    for event in events[-8:]:
        print(f"{event.t:06.2f} | {event.layer} | {event.event} | {event.detail}")


if __name__ == "__main__":
    main()
