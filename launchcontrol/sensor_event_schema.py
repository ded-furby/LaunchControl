from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Any, Literal

DisplayClassification = Literal[
    "unknown",
    "background",
    "point_object",
    "extended_object",
    "training_object",
]

ReviewState = Literal[
    "none",
    "observe",
    "review",
]


@dataclass(frozen=True)
class SensorMeasurementEvent:
    event_id: str
    time_sec: float
    sensor_source: str
    range_bin: int | None = None
    doppler_bin: int | None = None
    azimuth_bin: int | None = None
    elevation_bin: int | None = None
    signal_quality: float | None = None
    display_note: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class SensorTrackDisplayEvent:
    event_id: str
    time_sec: float
    sensor_source: str
    track_id: str
    confidence: float
    classification_label: DisplayClassification = "unknown"
    review_state: ReviewState = "none"
    local_x: float | None = None
    local_y: float | None = None
    local_z: float | None = None
    velocity_x: float | None = None
    velocity_y: float | None = None
    velocity_z: float | None = None
    display_note: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class SensorEventBatch:
    source_name: str
    created_time_sec: float
    measurements: list[SensorMeasurementEvent] = field(default_factory=list)
    tracks: list[SensorTrackDisplayEvent] = field(default_factory=list)
    display_note: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_name": self.source_name,
            "created_time_sec": self.created_time_sec,
            "measurements": [measurement.to_dict() for measurement in self.measurements],
            "tracks": [track.to_dict() for track in self.tracks],
            "display_note": self.display_note,
            "metadata": dict(self.metadata),
        }


def empty_sensor_event_batch(source_name: str = "manual") -> SensorEventBatch:
    return SensorEventBatch(
        source_name=source_name,
        created_time_sec=0.0,
        measurements=[],
        tracks=[],
        display_note="No sensor display events loaded.",
        metadata={},
    )
