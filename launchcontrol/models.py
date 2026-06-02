from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    name: str
    steps: int
    dt: float
    sensor_noise: float
    missed_detection_period: int
    track_confirm_after: int
    quality_threshold: float
    countdown_steps: int
    seed: int


@dataclass(frozen=True)
class TruthState:
    t: float
    x: float
    y: float
    vx: float
    vy: float


@dataclass(frozen=True)
class Measurement:
    t: float
    x: float
    y: float
    detected: bool


@dataclass(frozen=True)
class TrackEstimate:
    t: float
    x: float
    y: float
    vx: float
    vy: float
    quality: float
    age: int


@dataclass(frozen=True)
class EngagementDecision:
    t: float
    authorized: bool
    reason: str
    quality: float


@dataclass(frozen=True)
class VehicleState:
    t: float
    x: float
    y: float
    vx: float
    vy: float


@dataclass(frozen=True)
class ReplayEvent:
    t: float
    layer: str
    event: str
    detail: str
