from launchcontrol.hardware_schema import empty_launcher_profile
from launchcontrol.launcher_analysis import analyze_launcher


def test_blank_profile_is_not_simulation_ready() -> None:
    profile = empty_launcher_profile()
    analysis = analyze_launcher(profile)

    assert analysis.simulation_ready is False
    assert analysis.blocking_issues
    assert analysis.readiness["score"] == 0


def test_complete_profile_runs_analysis() -> None:
    profile = empty_launcher_profile()
    sections = profile["sections"]

    for section_values in sections.values():
        for field in section_values:
            section_values[field] = "1"

    sections["launcher_frame"]["frame_type"] = "test stand"
    sections["launcher_frame"]["stowed_length_in"] = "120"
    sections["launcher_frame"]["stowed_width_in"] = "60"
    sections["launcher_frame"]["stowed_height_in"] = "80"
    sections["launcher_frame"]["gross_weight_lb"] = "1000"
    sections["launcher_frame"]["center_of_gravity_z_in"] = "20"

    sections["launch_interface"]["elevation_min_deg"] = "0"
    sections["launch_interface"]["elevation_max_deg"] = "60"
    sections["launch_interface"]["mechanical_stop_present"] = "yes"

    sections["actuation"]["elevation_actuator_force_lb"] = "5000"
    sections["actuation"]["stroke_in"] = "24"
    sections["actuation"]["extension_time_sec"] = "30"

    sections["power"]["primary_voltage_vdc"] = "24"
    sections["power"]["peak_current_a"] = "50"
    sections["power"]["average_current_a"] = "20"
    sections["power"]["estimated_runtime_min"] = "30"
    sections["power"]["backup_power_available"] = "yes"

    sections["controller"]["digital_input_count"] = "16"
    sections["controller"]["digital_output_count"] = "8"
    sections["controller"]["analog_input_count"] = "4"

    sections["sensors"]["elevation_feedback_type"] = "analog encoder"
    sections["sensors"]["azimuth_feedback_type"] = "analog encoder"
    sections["sensors"]["stowed_switch_present"] = "yes"
    sections["sensors"]["deployed_switch_present"] = "yes"
    sections["sensors"]["door_or_cover_sensor_present"] = "yes"
    sections["sensors"]["fault_feedback_present"] = "yes"

    sections["safety_interlocks"]["emergency_stop_present"] = "yes"
    sections["safety_interlocks"]["safe_arm_state_defined"] = "yes"
    sections["safety_interlocks"]["inhibit_inputs_defined"] = "yes"
    sections["safety_interlocks"]["operator_confirm_required"] = "yes"
    sections["safety_interlocks"]["maintenance_lockout_defined"] = "yes"

    sections["simulation_inputs"]["time_step_sec"] = "0.5"
    sections["simulation_inputs"]["command_latency_ms"] = "50"
    sections["simulation_inputs"]["actuator_response_delay_ms"] = "100"
    sections["simulation_inputs"]["sensor_noise_percent"] = "1"
    sections["simulation_inputs"]["fault_injection_enabled"] = "no"

    analysis = analyze_launcher(profile)

    assert analysis.readiness["score"] == 100.0
    assert analysis.io.required_digital_inputs >= 5
    assert analysis.power.peak_power_w == 1200
    assert analysis.geometry.required_angle_travel_deg == 60
