from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

from .adapters.propnav_adapter import find_propnav_trajectories, parse_txyz_file
from .assets.builtin_savage_catalog import get_builtin_savage_assets
from .assets.savage_importer import build_savage_asset_catalog
from .sensor_event_loader import load_first_sensor_event_batch


@dataclass(frozen=True)
class LibraryItem:
    library_type: str
    name: str
    source: str
    status: str
    detail: str
    provides: list[str]
    useful_for: list[str]
    still_missing: list[str]
    recommended_next_step: str
    metadata: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_loaded_library_items() -> list[LibraryItem]:
    items: list[LibraryItem] = []
    items.extend(_build_savage_items())
    items.extend(_build_propnav_items())
    items.extend(_build_sensor_event_items())
    return items


def _build_savage_items() -> list[LibraryItem]:
    items: list[LibraryItem] = []
    for asset in get_builtin_savage_assets():
        items.append(
            LibraryItem(
                library_type="Savage Built In",
                name=str(asset.get("title", asset.get("name", "Savage asset"))),
                source=str(asset.get("index_url", "built in catalog")),
                status="AVAILABLE",
                detail=str(asset.get("description", "Built in Savage catalog asset.")),
                provides=[
                    "Visual scene reference",
                    "Asset source links",
                    "Model title, description, creator, and dates",
                    "Related X3D, JSON, Python, HTML, VRML, and Turtle links",
                    "Named scene elements and viewpoints",
                    "Prototype names and display control labels",
                ],
                useful_for=[
                    "Choosing a reference visual model",
                    "Building an asset library list",
                    "Showing source traceability in reports",
                    "Planning a future X3D or generated Python importer",
                    "Giving the UI a richer visual context without pretending to know hardware values",
                ],
                still_missing=[
                    "Real frame dimensions",
                    "Real weight and center of gravity",
                    "Actuator geometry",
                    "Power data",
                    "Controller I/O",
                    "Sensors and interlocks",
                    "Validated engineering values",
                ],
                recommended_next_step="Add a Select Asset action that stores this visual reference in the active launcher profile.",
                metadata=dict(asset),
            )
        )

    catalog = build_savage_asset_catalog()
    for asset in catalog.assets:
        items.append(
            LibraryItem(
                library_type="Savage Local Asset",
                name=asset.name,
                source=asset.source_path,
                status="LOADED",
                detail=asset.description,
                provides=[
                    "Local visual asset file",
                    "Extracted title or filename",
                    "Extracted description when available",
                    "Related local sidecar files when available",
                ],
                useful_for=[
                    "Selecting a local visual reference",
                    "Linking a profile to a local source file",
                    "Preparing a future preview or model viewer",
                    "Tracking exactly which downloaded asset was used",
                ],
                still_missing=[
                    "Real hardware dimensions unless manually entered",
                    "Weight and center of gravity",
                    "Actuation data",
                    "Power and controller data",
                    "Sensor and interlock mapping",
                ],
                recommended_next_step="Use this as the selected visual reference, then complete the hardware profile matrix manually.",
                metadata=asset.to_dict(),
            )
        )
    return items


def _build_propnav_items() -> list[LibraryItem]:
    items: list[LibraryItem] = []
    for path in find_propnav_trajectories():
        try:
            trajectory = parse_txyz_file(path)
            status = "LOADED" if trajectory.point_count > 0 else "EMPTY"
            detail = f"{trajectory.point_count} points, {trajectory.column_count} numeric columns"
            metadata = trajectory.to_dict()
            provides = [
                "External trajectory point set",
                "Point count",
                "Column count",
                "Numeric replay path data",
            ]
            useful_for = [
                "Drawing a trajectory overlay",
                "Checking replay file quality",
                "Comparing external path timing against scenario timing",
                "Testing import and visualization plumbing",
            ]
            still_missing = [
                "Column meaning if the source file is not documented",
                "Coordinate frame definition",
                "Units",
                "Connection to launcher hardware profile",
            ]
            recommended_next_step = "Map trajectory columns to named fields such as time, x, y, z, and optional target coordinates."
        except Exception as error:
            status = "ERROR"
            detail = str(error)
            metadata = {"source_path": str(path)}
            provides = ["File path only"]
            useful_for = ["Debugging a failed import"]
            still_missing = ["Readable numeric trajectory data"]
            recommended_next_step = "Open the file and confirm it contains numeric rows."

        items.append(
            LibraryItem(
                library_type="propNav Trajectory",
                name=Path(path).name,
                source=str(path),
                status=status,
                detail=detail,
                provides=provides,
                useful_for=useful_for,
                still_missing=still_missing,
                recommended_next_step=recommended_next_step,
                metadata=metadata,
            )
        )
    return items


def _build_sensor_event_items() -> list[LibraryItem]:
    batch = load_first_sensor_event_batch()
    measurement_count = len(batch.measurements)
    track_count = len(batch.tracks)
    if measurement_count == 0 and track_count == 0:
        return []

    return [
        LibraryItem(
            library_type="Sensor Display Events",
            name=batch.source_name,
            source="sample_data/sensor_events",
            status="LOADED",
            detail=f"{measurement_count} measurements, {track_count} track display records",
            provides=[
                "Display measurement records",
                "Display track records",
                "Confidence and classification labels when present",
                "Local position and velocity fields when present",
                "Display notes and metadata",
            ],
            useful_for=[
                "Populating a neutral event timeline",
                "Showing sensor data availability in the matrix",
                "Testing the display event schema",
                "Separating sensor display records from hardware profile data",
            ],
            still_missing=[
                "Visualization layer for measurement and track records",
                "File selection when more than one event batch exists",
                "Validation report for missing optional fields",
                "Export section in readiness report",
            ],
            recommended_next_step="Add a display event preview panel that plots local_x and local_y when track records contain position fields.",
            metadata=batch.to_dict(),
        )
    ]
