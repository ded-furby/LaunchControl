from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

from .propnav_adapter import parse_txyz_file
from ..external_project_discovery import get_propnav_search_dirs


@dataclass(frozen=True)
class PropNavCase:
    case_id: str
    title: str
    category: str
    method_label: str
    navigation_constant: int
    target_turn_g: int
    expected_file_name: str
    source_url: str
    assumptions: list[str]
    useful_for: list[str]
    still_missing: list[str]

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["trajectory_status"] = get_case_trajectory_status(self.case_id)
        return data


PROPNAV_PROJECT_URL = "https://gedeschaines.github.io/propNav/"

PROPNAV_SAMPLE_CASES: tuple[PropNavCase, ...] = (
    PropNavCase(
        case_id="1240",
        title="Sample trajectory case 1240",
        category="Educational point mass trajectory sample",
        method_label="Cataloged proportional navigation sample",
        navigation_constant=4,
        target_turn_g=0,
        expected_file_name="TXYZ.OUT.1240",
        source_url=PROPNAV_PROJECT_URL,
        assumptions=[
            "External point mass trajectory sample",
            "Use as replay data only",
            "Case ID encodes sample family, method, navigation constant, and target turn setting",
        ],
        useful_for=[
            "Testing a straight or low maneuver replay path",
            "Checking trajectory file import",
            "Verifying the visual replay canvas",
        ],
        still_missing=[
            "Trajectory file must exist in sample_data/propnav, propNav/out, or threeD/txyz",
            "Coordinate frame and units must be confirmed from the source file context",
            "Launcher hardware values remain user supplied",
        ],
    ),
    PropNavCase(
        case_id="1243",
        title="Sample trajectory case 1243",
        category="Educational point mass trajectory sample",
        method_label="Cataloged proportional navigation sample",
        navigation_constant=4,
        target_turn_g=3,
        expected_file_name="TXYZ.OUT.1243",
        source_url=PROPNAV_PROJECT_URL,
        assumptions=[
            "External point mass trajectory sample",
            "Use as replay data only",
            "Case ID indicates a higher target turn setting than 1240",
        ],
        useful_for=[
            "Testing a more curved replay path",
            "Comparing imported trajectory shape against a lower turn case",
            "Demonstrating how external trajectory assumptions change the visualization",
        ],
        still_missing=[
            "Trajectory file must exist in sample_data/propnav, propNav/out, or threeD/txyz",
            "Column meaning should be mapped before using values in reports",
            "Launcher hardware values remain user supplied",
        ],
    ),
    PropNavCase(
        case_id="1246",
        title="Sample trajectory case 1246",
        category="Educational point mass trajectory sample",
        method_label="Cataloged proportional navigation sample",
        navigation_constant=4,
        target_turn_g=6,
        expected_file_name="TXYZ.OUT.1246",
        source_url=PROPNAV_PROJECT_URL,
        assumptions=[
            "External point mass trajectory sample",
            "Use as replay data only",
            "Case ID indicates a higher turn setting than 1243",
        ],
        useful_for=[
            "Stress testing trajectory visualization scaling",
            "Checking whether a replay path remains readable under stronger curvature",
            "Comparing sample cases in the GUI selector",
        ],
        still_missing=[
            "Trajectory file must exist in sample_data/propnav, propNav/out, or threeD/txyz",
            "Coordinate frame and units must be confirmed from the source file context",
            "Launcher hardware values remain user supplied",
        ],
    ),
    PropNavCase(
        case_id="2130",
        title="Sample trajectory case 2130",
        category="Educational point mass trajectory sample",
        method_label="Cataloged proportional navigation sample",
        navigation_constant=3,
        target_turn_g=0,
        expected_file_name="TXYZ.OUT.2130",
        source_url=PROPNAV_PROJECT_URL,
        assumptions=[
            "External point mass trajectory sample",
            "Use as replay data only",
            "Case ID belongs to a different sample family than the 124x cases",
        ],
        useful_for=[
            "Comparing a different sample family",
            "Testing multi case catalog selection",
            "Checking trajectory replay availability status",
        ],
        still_missing=[
            "Trajectory file must exist in sample_data/propnav, propNav/out, or threeD/txyz",
            "Case family meaning should be reviewed against the source project page",
            "Launcher hardware values remain user supplied",
        ],
    ),
    PropNavCase(
        case_id="2230",
        title="Sample trajectory case 2230",
        category="Educational point mass trajectory sample",
        method_label="Cataloged proportional navigation sample",
        navigation_constant=3,
        target_turn_g=0,
        expected_file_name="TXYZ.OUT.2230",
        source_url=PROPNAV_PROJECT_URL,
        assumptions=[
            "External point mass trajectory sample",
            "Use as replay data only",
            "Case ID belongs to another sample method or family bucket",
        ],
        useful_for=[
            "Comparing different sample method or family buckets",
            "Testing catalog table sorting and selection",
            "Checking trajectory replay availability status",
        ],
        still_missing=[
            "Trajectory file must exist in sample_data/propnav, propNav/out, or threeD/txyz",
            "Case family meaning should be reviewed against the source project page",
            "Launcher hardware values remain user supplied",
        ],
    ),
)


def get_propnav_cases() -> list[PropNavCase]:
    return list(PROPNAV_SAMPLE_CASES)


def get_propnav_case(case_id: str) -> PropNavCase | None:
    for case in PROPNAV_SAMPLE_CASES:
        if case.case_id == case_id:
            return case
    return None


def get_case_trajectory_path(case_id: str, directory: str | Path | None = None) -> Path:
    case = get_propnav_case(case_id)
    file_name = case.expected_file_name if case is not None else f"TXYZ.OUT.{case_id}"
    roots = [Path(directory)] if directory is not None else get_propnav_search_dirs()
    for root in roots:
        candidate = root / file_name
        if candidate.exists():
            return candidate
    return Path("sample_data/propnav") / file_name


def get_case_trajectory_status(case_id: str, directory: str | Path | None = None) -> dict[str, Any]:
    path = get_case_trajectory_path(case_id, directory)
    if not path.exists():
        searched = [str(path_item) for path_item in (get_propnav_search_dirs() if directory is None else [Path(directory)])]
        return {
            "available": False,
            "path": str(path),
            "point_count": 0,
            "column_count": 0,
            "searched_dirs": searched,
            "message": "Missing trajectory file in discovered propNav search folders.",
        }

    trajectory = parse_txyz_file(path)
    return {
        "available": trajectory.point_count > 0,
        "path": str(path),
        "point_count": trajectory.point_count,
        "column_count": trajectory.column_count,
        "searched_dirs": [str(path_item) for path_item in (get_propnav_search_dirs() if directory is None else [Path(directory)])],
        "message": f"Loaded {trajectory.point_count} points and {trajectory.column_count} columns.",
    }


def get_propnav_case_catalog() -> list[dict[str, Any]]:
    return [case.to_dict() for case in PROPNAV_SAMPLE_CASES]
