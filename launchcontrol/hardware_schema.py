from __future__ import annotations

import json
from pathlib import Path
from typing import Any


REQUIRED_FIELDS: dict[str, list[str]] = {
    "launcher_frame": [
        "frame_type",
        "stowed_length_in",
        "stowed_width_in",
        "stowed_height_in",
        "gross_weight_lb",
        "center_of_gravity_x_in",
        "center_of_gravity_y_in",
        "center_of_gravity_z_in",
    ],
    "launch_interface": [
        "rail_or_tube_count",
        "interface_type",
        "azimuth_travel_deg",
        "elevation_min_deg",
        "elevation_max_deg",
        "mechanical_stop_present",
    ],
    "actuation": [
        "elevation_actuator_type",
        "elevation_actuator_force_lb",
        "stroke_in",
        "extension_time_sec",
        "brake_or_hold_method",
        "manual_override_method",
    ],
    "power": [
        "primary_voltage_vdc",
        "peak_current_a",
        "average_current_a",
        "backup_power_available",
        "estimated_runtime_min",
    ],
    "controller": [
        "controller_type",
        "io_voltage_vdc",
        "digital_input_count",
        "digital_output_count",
        "analog_input_count",
        "communication_bus",
        "update_rate_hz",
    ],
    "sensors": [
        "elevation_feedback_type",
        "azimuth_feedback_type",
        "stowed_switch_present",
        "deployed_switch_present",
        "door_or_cover_sensor_present",
        "fault_feedback_present",
    ],
    "safety_interlocks": [
        "emergency_stop_present",
        "safe_arm_state_defined",
        "inhibit_inputs_defined",
        "operator_confirm_required",
        "maintenance_lockout_defined",
    ],
    "simulation_inputs": [
        "time_step_sec",
        "command_latency_ms",
        "actuator_response_delay_ms",
        "sensor_noise_percent",
        "fault_injection_enabled",
    ],
}

FIELD_HINTS: dict[str, str] = {
    "frame_type": "Describe the physical launcher structure, such as skid, trailer, pallet, or fixed stand.",
    "stowed_length_in": "Overall stowed length in inches.",
    "stowed_width_in": "Overall stowed width in inches.",
    "stowed_height_in": "Overall stowed height in inches.",
    "gross_weight_lb": "Total estimated launcher weight in pounds.",
    "center_of_gravity_x_in": "Longitudinal center of gravity from the chosen datum.",
    "center_of_gravity_y_in": "Lateral center of gravity from the chosen datum.",
    "center_of_gravity_z_in": "Vertical center of gravity from the chosen datum.",
    "rail_or_tube_count": "Number of launcher positions in the simulated launcher model.",
    "interface_type": "Define the mechanical interface used by the launcher model.",
    "azimuth_travel_deg": "Total azimuth travel used by the simulated position controller.",
    "elevation_min_deg": "Minimum commanded elevation for simulation.",
    "elevation_max_deg": "Maximum commanded elevation for simulation.",
    "mechanical_stop_present": "State whether mechanical stop limits are represented.",
    "elevation_actuator_type": "Actuator family used for the simulated elevation axis.",
    "elevation_actuator_force_lb": "Available actuator force for simulated motion checks.",
    "stroke_in": "Actuator stroke used by the simulated motion model.",
    "extension_time_sec": "Expected full stroke extension time used by the timing model.",
    "brake_or_hold_method": "How the simulated axis holds position after motion.",
    "manual_override_method": "How a user would model recovery or manual movement.",
    "primary_voltage_vdc": "Primary electrical bus voltage.",
    "peak_current_a": "Peak current draw for sizing checks.",
    "average_current_a": "Average current draw during simulated operation.",
    "backup_power_available": "Whether backup power is represented in the simulation.",
    "estimated_runtime_min": "Estimated runtime for the selected power source.",
    "controller_type": "PLC, microcontroller, industrial PC, or other controller family.",
    "io_voltage_vdc": "Signal voltage used by controller inputs and outputs.",
    "digital_input_count": "Available digital input count.",
    "digital_output_count": "Available digital output count.",
    "analog_input_count": "Available analog input count.",
    "communication_bus": "Local communication bus used in the simulated control stack.",
    "update_rate_hz": "Controller update rate used by the simulation loop.",
    "elevation_feedback_type": "Feedback source for elevation position.",
    "azimuth_feedback_type": "Feedback source for azimuth position.",
    "stowed_switch_present": "Whether a stowed indication exists.",
    "deployed_switch_present": "Whether a deployed indication exists.",
    "door_or_cover_sensor_present": "Whether cover or door state is represented.",
    "fault_feedback_present": "Whether hardware fault feedback is represented.",
    "emergency_stop_present": "Whether emergency stop state is represented.",
    "safe_arm_state_defined": "Whether the simulated controller has a safe state and active state.",
    "inhibit_inputs_defined": "Whether inhibit conditions are modeled.",
    "operator_confirm_required": "Whether the simulation requires an operator confirmation state.",
    "maintenance_lockout_defined": "Whether maintenance lockout is represented.",
    "time_step_sec": "Simulation step size.",
    "command_latency_ms": "Command delay used by the control simulation.",
    "actuator_response_delay_ms": "Delay between command and actuator response.",
    "sensor_noise_percent": "Noise level applied to simulated feedback signals.",
    "fault_injection_enabled": "Whether user enabled simulated faults for testing behavior.",
}


def empty_launcher_profile() -> dict[str, Any]:
    profile: dict[str, Any] = {
        "name": "Custom Launcher Hardware Profile",
        "description": "User supplied launcher hardware data used to unlock simulation.",
        "sections": {},
    }
    for section, fields in REQUIRED_FIELDS.items():
        profile["sections"][section] = {field: "" for field in fields}
    return profile


def load_hardware_profile(path: str | Path) -> dict[str, Any]:
    profile_path = Path(path)
    with profile_path.open("r", encoding="utf-8") as handle:
        profile = json.load(handle)
    return normalize_hardware_profile(profile)


def save_hardware_profile(profile: dict[str, Any], path: str | Path) -> None:
    profile_path = Path(path)
    profile_path.parent.mkdir(parents=True, exist_ok=True)
    normalized = normalize_hardware_profile(profile)
    with profile_path.open("w", encoding="utf-8") as handle:
        json.dump(normalized, handle, indent=2)
        handle.write("\n")


def normalize_hardware_profile(profile: dict[str, Any]) -> dict[str, Any]:
    normalized = {
        "name": str(profile.get("name", "Custom Launcher Hardware Profile")),
        "description": str(profile.get("description", "")),
        "sections": {},
    }
    source_sections = profile.get("sections", {})
    if not isinstance(source_sections, dict):
        source_sections = {}
    for section, fields in REQUIRED_FIELDS.items():
        source_values = source_sections.get(section, {})
        if not isinstance(source_values, dict):
            source_values = {}
        normalized["sections"][section] = {field: source_values.get(field, "") for field in fields}
    return normalized


def check_hardware_readiness(profile: dict[str, Any]) -> dict[str, Any]:
    normalized = normalize_hardware_profile(profile)
    missing: list[dict[str, str]] = []
    completed = 0
    total = 0

    for section, fields in REQUIRED_FIELDS.items():
        section_values = normalized["sections"].get(section, {})
        for field in fields:
            total += 1
            value = section_values.get(field, "")
            if value is None or str(value).strip() == "":
                missing.append(
                    {
                        "section": section,
                        "field": field,
                        "hint": FIELD_HINTS.get(field, "Enter this value before running the simulator."),
                    }
                )
            else:
                completed += 1

    score = 0 if total == 0 else round((completed / total) * 100, 1)
    return {
        "ready": len(missing) == 0,
        "score": score,
        "completed": completed,
        "total": total,
        "missing": missing,
    }
