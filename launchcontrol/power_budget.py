from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

from .profile_values import get_bool, get_float


@dataclass(frozen=True)
class PowerBudgetAnalysis:
    primary_voltage_vdc: float
    peak_current_a: float
    average_current_a: float
    estimated_runtime_min: float
    peak_power_w: float
    average_power_w: float
    estimated_energy_wh: float
    backup_power_available: bool
    issues: list[str]
    recommendations: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def analyze_power_budget(profile: dict[str, Any]) -> PowerBudgetAnalysis:
    voltage = get_float(profile, "power", "primary_voltage_vdc")
    peak_current = get_float(profile, "power", "peak_current_a")
    average_current = get_float(profile, "power", "average_current_a")
    runtime_min = get_float(profile, "power", "estimated_runtime_min")
    backup_available = get_bool(profile, "power", "backup_power_available")

    peak_power = voltage * peak_current
    average_power = voltage * average_current
    estimated_energy = average_power * runtime_min / 60.0

    issues: list[str] = []
    recommendations: list[str] = []

    if voltage <= 0:
        issues.append("Primary voltage is not usable for simulation.")
    if peak_current <= 0:
        issues.append("Peak current is not defined.")
    if average_current <= 0:
        issues.append("Average current is not defined.")
    if runtime_min <= 0:
        issues.append("Estimated runtime is not defined.")
    if average_current > peak_current and peak_current > 0:
        issues.append("Average current is greater than peak current, which is inconsistent.")
    if peak_power > 0 and average_power > 0 and peak_power < average_power:
        issues.append("Peak power is lower than average power, which is inconsistent.")
    if not backup_available:
        recommendations.append("Define whether backup power is required for controller hold state, safe shutdown, or recovery.")
    if voltage not in {12.0, 24.0, 28.0, 48.0} and voltage > 0:
        recommendations.append("Voltage is not one of the common low voltage DC buses. Confirm the selected controller and actuator support it.")
    if peak_power > 0:
        recommendations.append(f"Size wiring, protection, and supply for at least {peak_power:.1f} W peak plus engineering margin.")
    if estimated_energy > 0:
        recommendations.append(f"Minimum modeled energy is {estimated_energy:.1f} Wh before margin.")

    return PowerBudgetAnalysis(
        primary_voltage_vdc=voltage,
        peak_current_a=peak_current,
        average_current_a=average_current,
        estimated_runtime_min=runtime_min,
        peak_power_w=round(peak_power, 3),
        average_power_w=round(average_power, 3),
        estimated_energy_wh=round(estimated_energy, 3),
        backup_power_available=backup_available,
        issues=issues,
        recommendations=recommendations,
    )
