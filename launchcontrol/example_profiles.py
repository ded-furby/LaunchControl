from __future__ import annotations

from typing import Any

from .hardware_schema import empty_launcher_profile


def complete_launcher_example_profile() -> dict[str, Any]:
    profile = empty_launcher_profile()
    profile["name"] = "Complete Example Launcher Profile"
    profile["description"] = "Complete local simulator example used to unlock analysis and visual playback."
    sections = profile["sections"]

    sections["launcher_frame"].update(
        {
            "frame_type": "trailer mounted launcher test article",
            "stowed_length_in": "240",
            "stowed_width_in": "96",
            "stowed_height_in": "132",
            "gross_weight_lb": "8400",
            "center_of_gravity_x_in": "118",
            "center_of_gravity_y_in": "48",
            "center_of_gravity_z_in": "58",
        }
    )

    sections["launch_interface"].update(
        {
            "rail_or_tube_count": "4",
            "interface_type": "user defined rail cradle",
            "azimuth_travel_deg": "0",
            "elevation_min_deg": "0",
            "elevation_max_deg": "65",
            "mechanical_stop_present": "yes",
        }
    )

    sections["actuation"].update(
        {
            "elevation_actuator_type": "electric linear actuator pair",
            "elevation_actuator_force_lb": "50000",
            "stroke_in": "48",
            "extension_time_sec": "55",
            "brake_or_hold_method": "self locking screw with brake release",
            "manual_override_method": "manual hydraulic backup pump",
        }
    )

    sections["power"].update(
        {
            "primary_voltage_vdc": "24",
            "peak_current_a": "150",
            "average_current_a": "55",
            "backup_power_available": "yes",
            "estimated_runtime_min": "45",
        }
    )

    sections["controller"].update(
        {
            "controller_type": "industrial PLC",
            "io_voltage_vdc": "24",
            "digital_input_count": "24",
            "digital_output_count": "16",
            "analog_input_count": "8",
            "communication_bus": "CANopen",
            "update_rate_hz": "50",
        }
    )

    sections["sensors"].update(
        {
            "elevation_feedback_type": "absolute rotary encoder",
            "azimuth_feedback_type": "fixed reference input",
            "stowed_switch_present": "yes",
            "deployed_switch_present": "yes",
            "door_or_cover_sensor_present": "yes",
            "fault_feedback_present": "yes",
        }
    )

    sections["safety_interlocks"].update(
        {
            "emergency_stop_present": "yes",
            "safe_arm_state_defined": "yes",
            "inhibit_inputs_defined": "yes",
            "operator_confirm_required": "yes",
            "maintenance_lockout_defined": "yes",
        }
    )

    sections["simulation_inputs"].update(
        {
            "time_step_sec": "0.5",
            "command_latency_ms": "75",
            "actuator_response_delay_ms": "150",
            "sensor_noise_percent": "0.5",
            "fault_injection_enabled": "no",
        }
    )

    return profile
