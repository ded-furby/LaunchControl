from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

from .profile_values import get_float


@dataclass(frozen=True)
class LauncherGeometryAnalysis:
    gross_weight_lb: float
    cg_z_in: float
    elevation_min_deg: float
    elevation_max_deg: float
    actuator_force_lb: float
    stroke_in: float
    extension_time_sec: float
    required_angle_travel_deg: float
    approximate_required_moment_in_lb: float
    approximate_available_moment_in_lb: float
    approximate_stroke_per_degree_in: float
    issues: list[str]
    recommendations: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def analyze_launcher_geometry(profile: dict[str, Any]) -> LauncherGeometryAnalysis:
    gross_weight = get_float(profile, "launcher_frame", "gross_weight_lb")
    cg_z = get_float(profile, "launcher_frame", "center_of_gravity_z_in")
    elevation_min = get_float(profile, "launch_interface", "elevation_min_deg")
    elevation_max = get_float(profile, "launch_interface", "elevation_max_deg")
    actuator_force = get_float(profile, "actuation", "elevation_actuator_force_lb")
    stroke = get_float(profile, "actuation", "stroke_in")
    extension_time = get_float(profile, "actuation", "extension_time_sec")

    angle_travel = elevation_max - elevation_min
    required_moment = gross_weight * max(cg_z, 0.0)
    # This is intentionally conservative and approximate because the actual actuator mounting geometry is not yet modeled.
    assumed_moment_arm = max(stroke * 0.5, 1.0)
    available_moment = actuator_force * assumed_moment_arm
    stroke_per_degree = 0.0 if angle_travel <= 0.0 else stroke / angle_travel

    issues: list[str] = []
    recommendations: list[str] = []

    if gross_weight <= 0.0:
        issues.append("Gross launcher weight is required for actuation checks.")
    if cg_z <= 0.0:
        issues.append("Vertical center of gravity is required for moment checks.")
    if elevation_max <= elevation_min:
        issues.append("Elevation maximum must be greater than elevation minimum.")
    if actuator_force <= 0.0:
        issues.append("Elevation actuator force is required.")
    if stroke <= 0.0:
        issues.append("Actuator stroke is required.")
    if extension_time <= 0.0:
        issues.append("Actuator extension time is required.")
    if required_moment > 0.0 and available_moment > 0.0 and available_moment < required_moment:
        issues.append("Approximate available actuator moment is below the approximate required launcher moment.")
    if stroke_per_degree > 0.0 and stroke_per_degree < 0.05:
        recommendations.append("Stroke per degree is very small. Verify the linkage has enough control resolution.")
    if stroke_per_degree > 0.5:
        recommendations.append("Stroke per degree is high. Verify packaging and actuator speed against motion time.")
    if extension_time > 0.0 and angle_travel > 0.0:
        recommendations.append(f"Approximate elevation rate is {angle_travel / extension_time:.2f} deg/sec before load effects.")
    recommendations.append("Add actuator base pin, rod pin, pivot, and CG coordinates for a real linkage calculation.")

    return LauncherGeometryAnalysis(
        gross_weight_lb=gross_weight,
        cg_z_in=cg_z,
        elevation_min_deg=elevation_min,
        elevation_max_deg=elevation_max,
        actuator_force_lb=actuator_force,
        stroke_in=stroke,
        extension_time_sec=extension_time,
        required_angle_travel_deg=round(angle_travel, 3),
        approximate_required_moment_in_lb=round(required_moment, 3),
        approximate_available_moment_in_lb=round(available_moment, 3),
        approximate_stroke_per_degree_in=round(stroke_per_degree, 5),
        issues=issues,
        recommendations=recommendations,
    )
