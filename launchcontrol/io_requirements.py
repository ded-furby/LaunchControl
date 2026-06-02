from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

from .profile_values import get_bool, get_int


@dataclass(frozen=True)
class IoAnalysis:
    required_digital_inputs: int
    required_digital_outputs: int
    required_analog_inputs: int
    available_digital_inputs: int
    available_digital_outputs: int
    available_analog_inputs: int
    digital_input_margin: int
    digital_output_margin: int
    analog_input_margin: int
    issues: list[str]
    recommendations: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def analyze_io(profile: dict[str, Any]) -> IoAnalysis:
    required_di = 0
    required_do = 0
    required_ai = 0
    issues: list[str] = []
    recommendations: list[str] = []

    # Safety and discrete status inputs.
    if get_bool(profile, "safety_interlocks", "emergency_stop_present"):
        required_di += 1
    else:
        issues.append("Emergency stop input is not defined.")

    if get_bool(profile, "sensors", "stowed_switch_present"):
        required_di += 1
    else:
        issues.append("Stowed verification switch is not defined.")

    if get_bool(profile, "sensors", "deployed_switch_present"):
        required_di += 1
    else:
        issues.append("Deployed verification switch is not defined.")

    if get_bool(profile, "sensors", "door_or_cover_sensor_present"):
        required_di += 1

    if get_bool(profile, "sensors", "fault_feedback_present"):
        required_di += 1
    else:
        recommendations.append("Add a fault feedback input so the simulator can model actuator or drive faults.")

    if get_bool(profile, "safety_interlocks", "inhibit_inputs_defined"):
        required_di += 1
    else:
        issues.append("Inhibit input logic is not defined.")

    if get_bool(profile, "safety_interlocks", "operator_confirm_required"):
        required_di += 1

    if get_bool(profile, "safety_interlocks", "maintenance_lockout_defined"):
        required_di += 1

    # Actuator outputs. The current simulator assumes extend, retract, and enable outputs for the elevation axis.
    if str(profile.get("sections", {}).get("actuation", {}).get("elevation_actuator_type", "")).strip():
        required_do += 3
    else:
        issues.append("Elevation actuator type is not defined.")

    # Analog feedback channels.
    elevation_feedback = str(profile.get("sections", {}).get("sensors", {}).get("elevation_feedback_type", "")).strip().lower()
    azimuth_feedback = str(profile.get("sections", {}).get("sensors", {}).get("azimuth_feedback_type", "")).strip().lower()
    if elevation_feedback and elevation_feedback not in {"switch", "limit switch", "none", "n/a"}:
        required_ai += 1
    else:
        issues.append("Continuous elevation feedback is not defined.")
    if azimuth_feedback and azimuth_feedback not in {"switch", "limit switch", "none", "n/a"}:
        required_ai += 1

    available_di = get_int(profile, "controller", "digital_input_count")
    available_do = get_int(profile, "controller", "digital_output_count")
    available_ai = get_int(profile, "controller", "analog_input_count")

    di_margin = available_di - required_di
    do_margin = available_do - required_do
    ai_margin = available_ai - required_ai

    if di_margin < 0:
        issues.append(f"Controller is short {-di_margin} digital input channels.")
    if do_margin < 0:
        issues.append(f"Controller is short {-do_margin} digital output channels.")
    if ai_margin < 0:
        issues.append(f"Controller is short {-ai_margin} analog input channels.")

    if di_margin < 2:
        recommendations.append("Reserve at least two spare digital inputs for future interlocks or fault contacts.")
    if do_margin < 1:
        recommendations.append("Reserve at least one spare digital output for future enable or indicator logic.")
    if ai_margin < 1:
        recommendations.append("Reserve at least one spare analog input for future feedback or diagnostic measurement.")

    return IoAnalysis(
        required_digital_inputs=required_di,
        required_digital_outputs=required_do,
        required_analog_inputs=required_ai,
        available_digital_inputs=available_di,
        available_digital_outputs=available_do,
        available_analog_inputs=available_ai,
        digital_input_margin=di_margin,
        digital_output_margin=do_margin,
        analog_input_margin=ai_margin,
        issues=issues,
        recommendations=recommendations,
    )
