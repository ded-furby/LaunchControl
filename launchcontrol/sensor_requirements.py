from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

from .profile_values import get_bool, get_value


@dataclass(frozen=True)
class SensorCoverageAnalysis:
    has_elevation_feedback: bool
    has_azimuth_feedback: bool
    has_stowed_switch: bool
    has_deployed_switch: bool
    has_door_or_cover_sensor: bool
    has_fault_feedback: bool
    issues: list[str]
    recommendations: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _defined(value: Any) -> bool:
    text = str(value).strip().lower()
    return text not in {"", "none", "n/a", "na", "not defined"}


def analyze_sensor_coverage(profile: dict[str, Any]) -> SensorCoverageAnalysis:
    elevation_feedback = _defined(get_value(profile, "sensors", "elevation_feedback_type"))
    azimuth_feedback = _defined(get_value(profile, "sensors", "azimuth_feedback_type"))
    stowed_switch = get_bool(profile, "sensors", "stowed_switch_present")
    deployed_switch = get_bool(profile, "sensors", "deployed_switch_present")
    door_sensor = get_bool(profile, "sensors", "door_or_cover_sensor_present")
    fault_feedback = get_bool(profile, "sensors", "fault_feedback_present")

    issues: list[str] = []
    recommendations: list[str] = []

    if not elevation_feedback:
        issues.append("Elevation feedback is required to verify launcher angle during simulation.")
    if not stowed_switch:
        issues.append("Stowed switch is required to verify starting and recovery state.")
    if not deployed_switch:
        issues.append("Deployed switch is required to verify deployed state.")
    if not fault_feedback:
        issues.append("Fault feedback is required to simulate detected actuator or controller failures.")
    if not azimuth_feedback:
        recommendations.append("Add azimuth feedback if the launcher has any commanded azimuth motion.")
    if not door_sensor:
        recommendations.append("Add a door or cover sensor if the launcher has any obstruction, cover, clamp, or protective enclosure.")

    if elevation_feedback and stowed_switch and deployed_switch:
        recommendations.append("Core position sensing is present. Next verify calibration ranges and signal scaling.")

    return SensorCoverageAnalysis(
        has_elevation_feedback=elevation_feedback,
        has_azimuth_feedback=azimuth_feedback,
        has_stowed_switch=stowed_switch,
        has_deployed_switch=deployed_switch,
        has_door_or_cover_sensor=door_sensor,
        has_fault_feedback=fault_feedback,
        issues=issues,
        recommendations=recommendations,
    )
