from __future__ import annotations

import random
from typing import Iterable

from .models import Measurement, Scenario, TruthState


def generate_truth(scenario: Scenario) -> Iterable[TruthState]:
    x = 0.0
    y = 100.0
    vx = 4.0
    vy = 1.2

    for step in range(scenario.steps):
        t = step * scenario.dt
        yield TruthState(t=t, x=x, y=y, vx=vx, vy=vy)
        x += vx * scenario.dt
        y += vy * scenario.dt


def generate_measurements(scenario: Scenario, truth: Iterable[TruthState]) -> Iterable[Measurement]:
    rng = random.Random(scenario.seed)

    for index, state in enumerate(truth):
        missed = scenario.missed_detection_period > 0 and index > 0 and index % scenario.missed_detection_period == 0

        if missed:
            yield Measurement(t=state.t, x=state.x, y=state.y, detected=False)
            continue

        measured_x = state.x + rng.uniform(-scenario.sensor_noise, scenario.sensor_noise)
        measured_y = state.y + rng.uniform(-scenario.sensor_noise, scenario.sensor_noise)
        yield Measurement(t=state.t, x=measured_x, y=measured_y, detected=True)
