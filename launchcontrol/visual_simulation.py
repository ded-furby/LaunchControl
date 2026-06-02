from __future__ import annotations

from dataclasses import dataclass, field

from .engagement import evaluate_track
from .launch_sequence import LaunchSequence
from .models import EngagementDecision, Measurement, Scenario, TrackEstimate, TruthState, VehicleState
from .sensor_sim import generate_measurements, generate_truth
from .tracking import AlphaBetaTracker
from .vehicle_sim import simulate_vehicle


@dataclass
class VisualSimulationState:
    index: int = 0
    truth: TruthState | None = None
    measurement: Measurement | None = None
    track: TrackEstimate | None = None
    decision: EngagementDecision | None = None
    vehicle: VehicleState | None = None
    data_points: dict[str, object] = field(default_factory=dict)
    message: str = "Ready"
    complete: bool = False


class VisualSimulation:
    def __init__(self, scenario: Scenario) -> None:
        self.scenario = scenario
        self.reset()

    def reset(self) -> VisualSimulationState:
        self.truth_states = list(generate_truth(self.scenario))
        self.measurements = list(generate_measurements(self.scenario, self.truth_states))
        self.tracker = AlphaBetaTracker()
        self.sequence = LaunchSequence(countdown_steps=self.scenario.countdown_steps)
        self.vehicle_states: list[VehicleState] = []
        self.vehicle_index = 0
        self.step_index = 0
        self.selected_track: TrackEstimate | None = None
        self.last_state = VisualSimulationState()
        return self.last_state

    def step(self) -> VisualSimulationState:
        if self.step_index >= len(self.measurements):
            self.last_state.complete = True
            self.last_state.message = "Simulation complete"
            return self.last_state

        truth = self.truth_states[self.step_index]
        measurement = self.measurements[self.step_index]

        if measurement.detected and self.sequence.state == "safe":
            self.sequence.apply(measurement.t, "track_observed", "synthetic observation accepted")

        track = self.tracker.update(measurement)
        decision = evaluate_track(self.scenario, track)

        if decision.authorized and self.sequence.state == "track_observed":
            self.sequence.apply(track.t, "track_confirmed", decision.reason)

        if decision.authorized and self.sequence.state == "track_confirmed":
            self.sequence.apply(track.t, "authorize_simulated_launch", decision.reason)
            self.sequence.apply(track.t, "start_countdown", "local training sequence started")
            self.selected_track = track

        if self.sequence.state == "countdown":
            self.sequence.apply(track.t, "tick", "local training countdown tick")

        if self.sequence.state == "launched" and self.selected_track is not None and not self.vehicle_states:
            self.vehicle_states = simulate_vehicle(track.t, self.selected_track, steps=12, dt=self.scenario.dt)

        vehicle = None
        if self.vehicle_states:
            if self.vehicle_index < len(self.vehicle_states):
                vehicle = self.vehicle_states[self.vehicle_index]
                self.vehicle_index += 1
            else:
                vehicle = self.vehicle_states[-1]
                if self.sequence.state == "launched":
                    self.sequence.apply(track.t, "complete_replay", "visual replay complete")

        data_points = {
            "time": round(track.t, 2),
            "sensor.x": round(measurement.x, 2),
            "sensor.y": round(measurement.y, 2),
            "sensor.detected": measurement.detected,
            "track.x": round(track.x, 2),
            "track.y": round(track.y, 2),
            "track.vx": round(track.vx, 2),
            "track.vy": round(track.vy, 2),
            "track.quality": round(track.quality, 2),
            "track.age": track.age,
            "gate.ready": decision.authorized,
            "sequence.state": self.sequence.state,
            "vehicle.x": round(vehicle.x, 2) if vehicle is not None else "",
            "vehicle.y": round(vehicle.y, 2) if vehicle is not None else "",
        }

        self.step_index += 1
        message = decision.reason if decision.authorized else f"Waiting: {decision.reason}"
        complete = self.sequence.state == "replay_complete"

        self.last_state = VisualSimulationState(
            index=self.step_index,
            truth=truth,
            measurement=measurement,
            track=track,
            decision=decision,
            vehicle=vehicle,
            data_points=data_points,
            message=message,
            complete=complete,
        )
        return self.last_state
