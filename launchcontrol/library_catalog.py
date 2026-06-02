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
        except Exception as error:
            status = "ERROR"
            detail = str(error)
            metadata = {"source_path": str(path)}

        items.append(
            LibraryItem(
                library_type="propNav Trajectory",
                name=Path(path).name,
                source=str(path),
                status=status,
                detail=detail,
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
            metadata=batch.to_dict(),
        )
    ]
