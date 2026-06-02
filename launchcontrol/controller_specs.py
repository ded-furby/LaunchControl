from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DATA_POINT_CATALOG: list[dict[str, str]] = [
    {"id": "time", "label": "Simulation time"},
    {"id": "sensor.x", "label": "Sensor X measurement"},
    {"id": "sensor.y", "label": "Sensor Y measurement"},
    {"id": "sensor.detected", "label": "Sensor detection flag"},
    {"id": "track.x", "label": "Tracked X estimate"},
    {"id": "track.y", "label": "Tracked Y estimate"},
    {"id": "track.vx", "label": "Tracked X velocity estimate"},
    {"id": "track.vy", "label": "Tracked Y velocity estimate"},
    {"id": "track.quality", "label": "Track quality"},
    {"id": "track.age", "label": "Track age"},
    {"id": "gate.ready", "label": "Decision gate ready"},
    {"id": "sequence.state", "label": "Sequence state"},
    {"id": "vehicle.x", "label": "Vehicle X"},
    {"id": "vehicle.y", "label": "Vehicle Y"},
]

DEFAULT_CONTROLLER_SPEC: dict[str, Any] = {
    "name": "Training Range Controller",
    "description": "Default fictional controller for the local visual simulator.",
    "data_points": [
        "time",
        "sensor.x",
        "sensor.y",
        "sensor.detected",
        "track.x",
        "track.y",
        "track.quality",
        "track.age",
        "gate.ready",
        "sequence.state",
        "vehicle.x",
        "vehicle.y",
    ],
    "nodes": [
        {
            "id": "sensor",
            "title": "Sensor Input",
            "data_points": ["sensor.x", "sensor.y", "sensor.detected"],
            "ready_when": {"sensor.detected": True},
        },
        {
            "id": "tracker",
            "title": "Tracker",
            "data_points": ["track.x", "track.y", "track.quality", "track.age"],
            "thresholds": {"track.age": {"gte": 3}},
        },
        {
            "id": "gate",
            "title": "Decision Gate",
            "data_points": ["gate.ready", "track.quality"],
            "ready_when": {"gate.ready": True},
        },
        {
            "id": "sequence",
            "title": "Sequence Controller",
            "data_points": ["sequence.state"],
        },
        {
            "id": "vehicle",
            "title": "Vehicle Sim",
            "data_points": ["vehicle.x", "vehicle.y"],
        },
    ],
}


def load_controller_specs(directory: str | Path = "controllers") -> list[dict[str, Any]]:
    controller_dir = Path(directory)
    specs: list[dict[str, Any]] = []

    if controller_dir.exists():
        for path in sorted(controller_dir.glob("*.json")):
            with path.open("r", encoding="utf-8") as handle:
                spec = json.load(handle)
                spec["source_path"] = str(path)
                specs.append(spec)

    if not specs:
        fallback = dict(DEFAULT_CONTROLLER_SPEC)
        fallback["source_path"] = "internal default"
        specs.append(fallback)

    return specs


def save_controller_spec(spec: dict[str, Any], directory: str | Path = "controllers") -> Path:
    controller_dir = Path(directory)
    controller_dir.mkdir(parents=True, exist_ok=True)

    raw_name = str(spec.get("name", "custom_controller")).strip().lower()
    safe_name = "".join(character if character.isalnum() else "_" for character in raw_name)
    while "__" in safe_name:
        safe_name = safe_name.replace("__", "_")
    safe_name = safe_name.strip("_") or "custom_controller"

    path = controller_dir / f"{safe_name}.json"
    clean_spec = dict(spec)
    clean_spec.pop("source_path", None)

    with path.open("w", encoding="utf-8") as handle:
        json.dump(clean_spec, handle, indent=2)
        handle.write("\n")

    return path


def get_value(data_points: dict[str, Any], point_id: str) -> Any:
    return data_points.get(point_id, "")


def evaluate_node(node: dict[str, Any], data_points: dict[str, Any]) -> bool:
    ready_when = node.get("ready_when", {})
    if isinstance(ready_when, dict):
        for point_id, expected in ready_when.items():
            if data_points.get(point_id) != expected:
                return False

    thresholds = node.get("thresholds", {})
    if isinstance(thresholds, dict):
        for point_id, checks in thresholds.items():
            value = data_points.get(point_id)
            if not isinstance(checks, dict):
                continue
            if "gte" in checks and not float(value or 0.0) >= float(checks["gte"]):
                return False
            if "lte" in checks and not float(value or 0.0) <= float(checks["lte"]):
                return False
            if "eq" in checks and value != checks["eq"]:
                return False

    return True
