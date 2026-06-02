from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

from .faults import FaultAnalysis, analyze_faults
from .hardware_schema import check_hardware_readiness
from .io_requirements import IoAnalysis, analyze_io
from .launcher_math import LauncherGeometryAnalysis, analyze_launcher_geometry
from .launcher_state_machine import build_nominal_state_sequence
from .power_budget import PowerBudgetAnalysis, analyze_power_budget
from .sensor_requirements import SensorCoverageAnalysis, analyze_sensor_coverage


@dataclass(frozen=True)
class LauncherAnalysis:
    readiness: dict[str, Any]
    io: IoAnalysis
    power: PowerBudgetAnalysis
    sensors: SensorCoverageAnalysis
    geometry: LauncherGeometryAnalysis
    faults: FaultAnalysis
    nominal_sequence: dict[str, Any]
    blocking_issues: list[str]
    recommendations: list[str]
    simulation_ready: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "readiness": self.readiness,
            "io": self.io.to_dict(),
            "power": self.power.to_dict(),
            "sensors": self.sensors.to_dict(),
            "geometry": self.geometry.to_dict(),
            "faults": self.faults.to_dict(),
            "nominal_sequence": self.nominal_sequence,
            "blocking_issues": self.blocking_issues,
            "recommendations": self.recommendations,
            "simulation_ready": self.simulation_ready,
        }


def analyze_launcher(profile: dict[str, Any]) -> LauncherAnalysis:
    readiness = check_hardware_readiness(profile)
    io = analyze_io(profile)
    power = analyze_power_budget(profile)
    sensors = analyze_sensor_coverage(profile)
    geometry = analyze_launcher_geometry(profile)
    faults = analyze_faults(profile)
    nominal_sequence = build_nominal_state_sequence()

    blocking_issues: list[str] = []
    recommendations: list[str] = []

    if not readiness["ready"]:
        blocking_issues.append("Required launcher hardware profile fields are still missing.")

    for source_name, issue_list in [
        ("I/O", io.issues),
        ("Power", power.issues),
        ("Sensors", sensors.issues),
        ("Geometry", geometry.issues),
        ("Faults", faults.issues),
    ]:
        for issue in issue_list:
            blocking_issues.append(f"{source_name}: {issue}")

    recommendations.extend(io.recommendations)
    recommendations.extend(power.recommendations)
    recommendations.extend(sensors.recommendations)
    recommendations.extend(geometry.recommendations)
    recommendations.extend(faults.recommendations)

    simulation_ready = len(blocking_issues) == 0

    return LauncherAnalysis(
        readiness=readiness,
        io=io,
        power=power,
        sensors=sensors,
        geometry=geometry,
        faults=faults,
        nominal_sequence=nominal_sequence,
        blocking_issues=blocking_issues,
        recommendations=recommendations,
        simulation_ready=simulation_ready,
    )
