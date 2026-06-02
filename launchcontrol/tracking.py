from __future__ import annotations

from .models import Measurement, TrackEstimate


class AlphaBetaTracker:
    def __init__(self, alpha: float = 0.85, beta: float = 0.15) -> None:
        self.alpha = alpha
        self.beta = beta
        self.initialized = False
        self.x = 0.0
        self.y = 0.0
        self.vx = 0.0
        self.vy = 0.0
        self.last_t = 0.0
        self.age = 0
        self.quality = 0.0

    def update(self, measurement: Measurement) -> TrackEstimate:
        if not self.initialized:
            self.initialized = True
            self.x = measurement.x
            self.y = measurement.y
            self.vx = 0.0
            self.vy = 0.0
            self.last_t = measurement.t
            self.age = 1 if measurement.detected else 0
            self.quality = 0.25 if measurement.detected else 0.0
            return self._estimate(measurement.t)

        dt = max(measurement.t - self.last_t, 1.0)
        predicted_x = self.x + self.vx * dt
        predicted_y = self.y + self.vy * dt

        if measurement.detected:
            residual_x = measurement.x - predicted_x
            residual_y = measurement.y - predicted_y
            self.x = predicted_x + self.alpha * residual_x
            self.y = predicted_y + self.alpha * residual_y
            self.vx = self.vx + (self.beta * residual_x / dt)
            self.vy = self.vy + (self.beta * residual_y / dt)
            self.age += 1
            self.quality = min(1.0, self.quality + 0.18)
        else:
            self.x = predicted_x
            self.y = predicted_y
            self.quality = max(0.0, self.quality - 0.12)

        self.last_t = measurement.t
        return self._estimate(measurement.t)

    def _estimate(self, t: float) -> TrackEstimate:
        return TrackEstimate(
            t=t,
            x=self.x,
            y=self.y,
            vx=self.vx,
            vy=self.vy,
            quality=self.quality,
            age=self.age,
        )
