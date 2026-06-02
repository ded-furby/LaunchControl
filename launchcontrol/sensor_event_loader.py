from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .sensor_event_schema import SensorEventBatch, SensorMeasurementEvent, SensorTrackDisplayEvent, empty_sensor_event_batch


def load_sensor_event_batch(path: str | Path) -> SensorEventBatch:
    source_path = Path(path)
    with source_path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    measurements = [
        SensorMeasurementEvent(
            event_id=str(item.get("event_id", "")),
            time_sec=float(item.get("time_sec", 0.0)),
            sensor_source=str(item.get("sensor_source", data.get("source_name", "unknown"))),
            range_bin=_optional_int(item.get("range_bin")),
            doppler_bin=_optional_int(item.get("doppler_bin")),
            azimuth_bin=_optional_int(item.get("azimuth_bin")),
            elevation_bin=_optional_int(item.get("elevation_bin")),
            signal_quality=_optional_float(item.get("signal_quality")),
            display_note=str(item.get("display_note", "")),
            metadata=_dict_value(item.get("metadata")),
        )
        for item in _list_value(data.get("measurements"))
    ]

    tracks = [
        SensorTrackDisplayEvent(
            event_id=str(item.get("event_id", "")),
            time_sec=float(item.get("time_sec", 0.0)),
            sensor_source=str(item.get("sensor_source", data.get("source_name", "unknown"))),
            track_id=str(item.get("track_id", "")),
            confidence=float(item.get("confidence", 0.0)),
            classification_label=str(item.get("classification_label", "unknown")),
            review_state=str(item.get("review_state", "none")),
            local_x=_optional_float(item.get("local_x")),
            local_y=_optional_float(item.get("local_y")),
            local_z=_optional_float(item.get("local_z")),
            velocity_x=_optional_float(item.get("velocity_x")),
            velocity_y=_optional_float(item.get("velocity_y")),
            velocity_z=_optional_float(item.get("velocity_z")),
            display_note=str(item.get("display_note", "")),
            metadata=_dict_value(item.get("metadata")),
        )
        for item in _list_value(data.get("tracks"))
    ]

    return SensorEventBatch(
        source_name=str(data.get("source_name", source_path.stem)),
        created_time_sec=float(data.get("created_time_sec", 0.0)),
        measurements=measurements,
        tracks=tracks,
        display_note=str(data.get("display_note", "")),
        metadata=_dict_value(data.get("metadata")),
    )


def load_first_sensor_event_batch(directory: str | Path = "sample_data/sensor_events") -> SensorEventBatch:
    root = Path(directory)
    if not root.exists():
        return empty_sensor_event_batch("sample_data/sensor_events")

    for path in sorted(root.glob("*.json")):
        if not path.is_file():
            continue
        batch = load_sensor_event_batch(path)
        if batch.measurements or batch.tracks:
            return batch

    return empty_sensor_event_batch(str(root))


def get_sensor_event_status(directory: str | Path = "sample_data/sensor_events") -> dict[str, Any]:
    batch = load_first_sensor_event_batch(directory)
    measurement_count = len(batch.measurements)
    track_count = len(batch.tracks)
    loaded = measurement_count > 0 or track_count > 0
    return {
        "loaded": loaded,
        "source_name": batch.source_name,
        "measurement_count": measurement_count,
        "track_count": track_count,
        "message": batch.display_note if batch.display_note else ("Sensor display events loaded." if loaded else "No sensor display events loaded."),
    }


def _optional_int(value: object) -> int | None:
    if value is None or str(value).strip() == "":
        return None
    return int(float(str(value)))


def _optional_float(value: object) -> float | None:
    if value is None or str(value).strip() == "":
        return None
    return float(str(value))


def _list_value(value: object) -> list[dict[str, Any]]:
    if isinstance(value, list):
        return [item for item in value if isinstance(item, dict)]
    return []


def _dict_value(value: object) -> dict[str, Any]:
    if isinstance(value, dict):
        return dict(value)
    return {}
