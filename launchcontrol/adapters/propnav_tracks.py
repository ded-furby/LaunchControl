from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

from .propnav_adapter import PropNavTrajectory, parse_txyz_file


@dataclass(frozen=True)
class PropNavTrackPoint:
    index: int
    time_sec: float | None
    x: float
    y: float
    z: float | None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class PropNavNamedTrack:
    name: str
    source_columns: list[int]
    points: list[PropNavTrackPoint]

    @property
    def point_count(self) -> int:
        return len(self.points)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "source_columns": list(self.source_columns),
            "point_count": self.point_count,
            "points": [point.to_dict() for point in self.points],
        }


@dataclass(frozen=True)
class PropNavNamedReplay:
    source_path: str
    raw_point_count: int
    raw_column_count: int
    time_column: int | None
    missile_track: PropNavNamedTrack | None
    target_track: PropNavNamedTrack | None
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_path": self.source_path,
            "raw_point_count": self.raw_point_count,
            "raw_column_count": self.raw_column_count,
            "time_column": self.time_column,
            "missile_track": self.missile_track.to_dict() if self.missile_track is not None else None,
            "target_track": self.target_track.to_dict() if self.target_track is not None else None,
            "notes": list(self.notes),
        }


def parse_named_propnav_file(path: str | Path) -> PropNavNamedReplay:
    return build_named_replay(parse_txyz_file(path))


def build_named_replay(trajectory: PropNavTrajectory) -> PropNavNamedReplay:
    notes: list[str] = []
    raw_rows = [point.values for point in trajectory.points]
    column_count = trajectory.column_count

    if not raw_rows:
        return PropNavNamedReplay(
            source_path=trajectory.source_path,
            raw_point_count=0,
            raw_column_count=column_count,
            time_column=None,
            missile_track=None,
            target_track=None,
            notes=["No numeric rows were parsed from the TXYZ file."],
        )

    layout = _infer_layout(column_count)
    notes.extend(layout["notes"])

    time_column = layout["time_column"]
    missile_columns = layout["missile_columns"]
    target_columns = layout["target_columns"]

    missile_track = _build_track("missile", raw_rows, time_column, missile_columns) if missile_columns else None
    target_track = _build_track("target", raw_rows, time_column, target_columns) if target_columns else None

    if missile_track is None:
        notes.append("No missile track could be inferred from the available columns.")
    if target_track is None:
        notes.append("No target track could be inferred from the available columns.")

    return PropNavNamedReplay(
        source_path=trajectory.source_path,
        raw_point_count=trajectory.point_count,
        raw_column_count=column_count,
        time_column=time_column,
        missile_track=missile_track,
        target_track=target_track,
        notes=notes,
    )


def _infer_layout(column_count: int) -> dict[str, Any]:
    if column_count >= 7:
        return {
            "time_column": 0,
            "missile_columns": [1, 2, 3],
            "target_columns": [4, 5, 6],
            "notes": [
                "Inferred TXYZ layout as time, missile x/y/z, target x/y/z.",
                "Extra columns are preserved in the raw trajectory but not drawn in the named replay overlay.",
            ],
        }
    if column_count == 6:
        return {
            "time_column": None,
            "missile_columns": [0, 1, 2],
            "target_columns": [3, 4, 5],
            "notes": ["Inferred TXYZ layout as missile x/y/z followed by target x/y/z with no time column."],
        }
    if column_count >= 4:
        return {
            "time_column": 0,
            "missile_columns": [1, 2, 3],
            "target_columns": [],
            "notes": ["Inferred TXYZ layout as time plus one x/y/z track."],
        }
    if column_count == 3:
        return {
            "time_column": None,
            "missile_columns": [0, 1, 2],
            "target_columns": [],
            "notes": ["Inferred TXYZ layout as one x/y/z track with no time column."],
        }
    if column_count == 2:
        return {
            "time_column": None,
            "missile_columns": [0, 1],
            "target_columns": [],
            "notes": ["Inferred TXYZ layout as one x/y track with no z or time column."],
        }
    return {
        "time_column": None,
        "missile_columns": [],
        "target_columns": [],
        "notes": ["Not enough columns to infer a named track."],
    }


def _build_track(
    name: str,
    raw_rows: list[tuple[float, ...]],
    time_column: int | None,
    columns: list[int],
) -> PropNavNamedTrack | None:
    points: list[PropNavTrackPoint] = []
    if not columns:
        return None

    for index, values in enumerate(raw_rows):
        if len(values) <= max(columns):
            continue
        time_sec = values[time_column] if time_column is not None and len(values) > time_column else None
        x = values[columns[0]]
        y = values[columns[1]] if len(columns) > 1 else 0.0
        z = values[columns[2]] if len(columns) > 2 else None
        points.append(
            PropNavTrackPoint(
                index=index,
                time_sec=time_sec,
                x=x,
                y=y,
                z=z,
            )
        )

    if not points:
        return None
    return PropNavNamedTrack(name=name, source_columns=columns, points=points)
