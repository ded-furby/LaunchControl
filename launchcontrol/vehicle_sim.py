from __future__ import annotations

from .models import TrackEstimate, VehicleState


def simulate_vehicle(start_time: float, track: TrackEstimate, steps: int, dt: float) -> list[VehicleState]:
    x = 0.0
    y = 0.0
    vx = max(1.0, track.x / max(steps, 1))
    vy = max(1.0, track.y / max(steps, 1))

    states: list[VehicleState] = []

    for index in range(steps):
        t = start_time + index * dt
        states.append(VehicleState(t=t, x=x, y=y, vx=vx, vy=vy))
        x += vx * dt
        y += vy * dt

    return states
