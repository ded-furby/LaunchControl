from __future__ import annotations

from pathlib import Path

from .engagement import evaluate_track
from .launch_sequence import LaunchSequence
from .models import ReplayEvent, Scenario, TrackEstimate, VehicleState
from .replay import write_replay
from .sensor_sim import generate_measurements, generate_truth
from .tracking import AlphaBetaTracker
from .vehicle_sim import simulate_vehicle


def run_simulation(scenario: Scenario, replay_path: str | Path | None = None) -> tuple[list[ReplayEvent], list[VehicleState]]:
    tracker = AlphaBetaTracker()
    sequence = LaunchSequence(countdown_steps=scenario.countdown_steps)
    events: list[ReplayEvent] = []
    vehicle_states: list[VehicleState] = []
    selected_track: TrackEstimate | None = None

    truth = generate_truth(scenario)
    measurements = generate_measurements(scenario, truth)

    for measurement in measurements:
        if measurement.detected and sequence.state == "safe":
            sequence.apply(measurement.t, "track_observed", "synthetic sensor reported fictional object")

        track = tracker.update(measurement)
        decision = evaluate_track(scenario, track)

        events.append(
            ReplayEvent(
                t=track.t,
                layer="tracking",
                event="track_update",
                detail=f"x={track.x:.2f}, y={track.y:.2f}, quality={track.quality:.2f}, age={track.age}",
            )
        )

        if decision.authorized and sequence.state == "track_observed":
            sequence.apply(track.t, "track_confirmed", decision.reason)

        if decision.authorized and sequence.state == "track_confirmed":
            sequence.apply(track.t, "authorize_simulated_launch", decision.reason)
            sequence.apply(track.t, "start_countdown", "toy countdown started")
            selected_track = track

        if sequence.state == "countdown":
            sequence.apply(track.t, "tick", "toy countdown tick")

        if sequence.state == "launched" and selected_track is not None:
            vehicle_states = simulate_vehicle(track.t, selected_track, steps=10, dt=scenario.dt)
            sequence.apply(track.t + scenario.dt * 10, "complete_replay", "toy vehicle replay complete")
            break

    all_events = events + sequence.events

    if replay_path is not None:
        write_replay(replay_path, all_events, vehicle_states)

    return all_events, vehicle_states
