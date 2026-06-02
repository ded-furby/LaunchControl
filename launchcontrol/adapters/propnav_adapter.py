from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

from ..external_project_discovery import get_propnav_search_dirs


@dataclass(frozen=True)
class PropNavPoint:
    index: int
    values: tuple[float, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class PropNavTrajectory:
    source_path: str
    point_count: int
    column_count: int
    points: list[PropNavPoint]

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_path": self.source_path,
            "point_count": self.point_count,
            "column_count": self.column_count,
            "points": [point.to_dict() for point in self.points],
        }


@dataclass(frozen=True)
class PropNavStatus:
    loaded: bool
    source_path: str
    point_count: int
    column_count: int
    message: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def parse_txyz_file(path: str | Path) -> PropNavTrajectory:
    source = Path(path)
    points: list[PropNavPoint] = []
    max_columns = 0

    with source.open("r", encoding="utf-8", errors="ignore") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("#"):
                continue

            normalized = line.replace(",", " ")
            tokens = normalized.split()
            values: list[float] = []
            for token in tokens:
                try:
                    values.append(float(token))
                except ValueError:
                    values = []
                    break

            if not values:
                continue

            max_columns = max(max_columns, len(values))
            points.append(PropNavPoint(index=len(points), values=tuple(values)))

    return PropNavTrajectory(
        source_path=str(source),
        point_count=len(points),
        column_count=max_columns,
        points=points,
    )


def find_propnav_trajectories(directory: str | Path | None = None) -> list[Path]:
    roots = [Path(directory)] if directory is not None else get_propnav_search_dirs()
    matches: list[Path] = []

    for root in roots:
        if not root.exists():
            continue
        for pattern in ("TXYZ.OUT*", "*.out", "*.OUT", "*.txt", "*.csv"):
            matches.extend(sorted(root.glob(pattern)))

    unique: dict[str, Path] = {}
    for path in matches:
        if path.is_file():
            unique[str(path.resolve())] = path
    return list(unique.values())


def load_first_propnav_trajectory(directory: str | Path | None = None) -> PropNavTrajectory | None:
    for path in find_propnav_trajectories(directory):
        trajectory = parse_txyz_file(path)
        if trajectory.point_count > 0:
            return trajectory
    return None


def get_propnav_status(directory: str | Path | None = None) -> PropNavStatus:
    trajectory = load_first_propnav_trajectory(directory)
    if trajectory is None:
        return PropNavStatus(
            loaded=False,
            source_path="",
            point_count=0,
            column_count=0,
            message="No propNav trajectory file found. Checked sample_data/propnav plus discovered propNav and threeD folders.",
        )

    return PropNavStatus(
        loaded=True,
        source_path=trajectory.source_path,
        point_count=trajectory.point_count,
        column_count=trajectory.column_count,
        message=f"Loaded propNav trajectory with {trajectory.point_count} points and {trajectory.column_count} columns.",
    )
