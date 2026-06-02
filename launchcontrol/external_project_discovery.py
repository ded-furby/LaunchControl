from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ExternalProjectLocation:
    name: str
    path: str
    exists: bool
    useful_files: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


PROPNAV_CANDIDATE_DIRS: tuple[Path, ...] = (
    Path("propNav"),
    Path("propnav"),
    Path("third_party/propNav"),
    Path("third_party/propnav"),
    Path("external/propNav"),
    Path("external/propnav"),
)

THREED_CANDIDATE_DIRS: tuple[Path, ...] = (
    Path("threeD"),
    Path("threed"),
    Path("third_party/threeD"),
    Path("third_party/threed"),
    Path("external/threeD"),
    Path("external/threed"),
)

PROPNAV_USEFUL_FILES: tuple[str, ...] = (
    "propNav.py",
    "RK4_Solver.py",
    "pyThreeD.py",
    "out",
    "dat",
    "README.md",
)

THREED_USEFUL_FILES: tuple[str, ...] = (
    "src",
    "dat",
    "txyz",
    "README.md",
    "Makefile_Linux",
    "Makefile_Cygwin",
)


def find_propnav_project() -> ExternalProjectLocation | None:
    return _find_project("propNav", PROPNAV_CANDIDATE_DIRS, PROPNAV_USEFUL_FILES)


def find_threed_project() -> ExternalProjectLocation | None:
    return _find_project("threeD", THREED_CANDIDATE_DIRS, THREED_USEFUL_FILES)


def get_external_project_locations() -> list[ExternalProjectLocation]:
    locations: list[ExternalProjectLocation] = []
    propnav = find_propnav_project()
    threed = find_threed_project()
    if propnav is not None:
        locations.append(propnav)
    if threed is not None:
        locations.append(threed)
    return locations


def get_propnav_search_dirs() -> list[Path]:
    dirs: list[Path] = [Path("sample_data/propnav")]
    propnav = find_propnav_project()
    if propnav is not None:
        root = Path(propnav.path)
        dirs.extend([root / "out", root])
    threed = find_threed_project()
    if threed is not None:
        root = Path(threed.path)
        dirs.extend([root / "txyz", root / "out", root])
    return _unique_existing_dirs(dirs)


def _find_project(name: str, candidate_dirs: tuple[Path, ...], useful_files: tuple[str, ...]) -> ExternalProjectLocation | None:
    for root in candidate_dirs:
        if not root.exists() or not root.is_dir():
            continue
        found: list[str] = []
        for useful in useful_files:
            candidate = root / useful
            if candidate.exists():
                found.append(str(candidate))
        return ExternalProjectLocation(
            name=name,
            path=str(root),
            exists=True,
            useful_files=found,
        )
    return None


def _unique_existing_dirs(paths: list[Path]) -> list[Path]:
    unique: dict[str, Path] = {}
    for path in paths:
        if path.exists() and path.is_dir():
            unique[str(path.resolve())] = path
    return list(unique.values())
