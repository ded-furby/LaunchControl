from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

from .adapters.propnav_adapter import get_propnav_status
from .assets.savage_importer import get_savage_catalog_status
from .hardware_schema import FIELD_HINTS, REQUIRED_FIELDS, check_hardware_readiness
from .launcher_analysis import LauncherAnalysis, analyze_launcher
from .profile_values import get_bool, get_float
from .sensor_event_loader import get_sensor_event_status


@dataclass(frozen=True)
class MatrixRow:
    subsystem: str
    complete_percent: float
    status: str
    blocks: list[str]
    next_input: str
    why_it_matters: str
    required_inputs: list[str]
    tests: list[str]
    issues: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class SystemMatrix:
    rows: list[MatrixRow]
    overall_percent: float
    simulation_ready: bool
    critical_path: list[str]
    next_action: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "rows": [row.to_dict() for row in self.rows],
            "overall_percent": self.overall_percent,
            "simulation_ready": self.simulation_ready,
            "critical_path": self.critical_path,
            "next_action": self.next_action,
        }


def build_system_matrix(profile: dict[str, Any], analysis: LauncherAnalysis | None = None) -> SystemMatrix:
    launcher_analysis = analysis if analysis is not None else analyze_launcher(profile)
    readiness = check_hardware_readiness(profile)
    missing_by_section: dict[str, list[dict[str, str]]] = {}
    for item in readiness["missing"]:
        missing_by_section.setdefault(item["section"], []).append(item)

    rows = [
        _launcher_frame_row(profile, missing_by_section),
        _launch_interface_row(profile, missing_by_section),
        _actuation_row(profile, launcher_analysis, missing_by_section),
        _power_row(profile, launcher_analysis, missing_by_section),
        _controller_io_row(profile, launcher_analysis, missing_by_section),
        _sensors_row(profile, launcher_analysis, missing_by_section),
        _safety_row(profile, missing_by_section),
        _state_machine_row(profile, launcher_analysis, missing_by_section),
        _faults_row(profile, launcher_analysis, missing_by_section),
        _simulation_inputs_row(profile, missing_by_section),
        _sensor_display_events_row(),
        _visual_asset_library_row(),
        _external_stack_row(),
        _reporting_row(launcher_analysis),
    ]

    overall = round(sum(row.complete_percent for row in rows) / max(len(rows), 1), 1)
    critical_path = [row.subsystem for row in rows if row.status != "Ready"]
    next_action = "System matrix complete. Review simulation assumptions before running."
    for row in rows:
        if row.status == "Blocked":
            next_action = f"Complete {row.subsystem}: {row.next_input}"
            break
    else:
        for row in rows:
            if row.status == "Needs Review":
                next_action = f"Review {row.subsystem}: {row.next_input}"
                break

    return SystemMatrix(
        rows=rows,
        overall_percent=overall,
        simulation_ready=launcher_analysis.simulation_ready,
        critical_path=critical_path,
        next_action=next_action,
    )


def _section_percent(section: str, missing_by_section: dict[str, list[dict[str, str]]]) -> float:
    total = len(REQUIRED_FIELDS.get(section, []))
    missing = len(missing_by_section.get(section, []))
    if total == 0:
        return 100.0
    return round(((total - missing) / total) * 100, 1)


def _next_missing(section: str, missing_by_section: dict[str, list[dict[str, str]]]) -> str:
    missing = missing_by_section.get(section, [])
    if not missing:
        return "No missing required input."
    item = missing[0]
    field = item["field"]
    hint = FIELD_HINTS.get(field, "Define this value.")
    return f"{field}: {hint}"


def _status(percent: float, issues: list[str]) -> str:
    if percent < 100.0:
        return "Blocked"
    if issues:
        return "Needs Review"
    return "Ready"


def _fields(section: str) -> list[str]:
    return list(REQUIRED_FIELDS.get(section, []))


def _launcher_frame_row(profile: dict[str, Any], missing_by_section: dict[str, list[dict[str, str]]]) -> MatrixRow:
    percent = _section_percent("launcher_frame", missing_by_section)
    issues: list[str] = []
    if get_float(profile, "launcher_frame", "gross_weight_lb") <= 0:
        issues.append("Gross weight must be greater than zero.")
    if get_float(profile, "launcher_frame", "center_of_gravity_z_in") <= 0:
        issues.append("Vertical center of gravity is required for lift moment checks.")
    return MatrixRow(
        subsystem="Launcher Frame",
        complete_percent=percent,
        status=_status(percent, issues),
        blocks=["Actuation", "Transport envelope", "Power sizing", "Stability review"],
        next_input=_next_missing("launcher_frame", missing_by_section),
        why_it_matters="The frame defines size, mass, datum, and center of gravity. Every load and motion check depends on it.",
        required_inputs=_fields("launcher_frame"),
        tests=["Envelope check", "CG sanity check", "Gross weight completeness check"],
        issues=issues,
    )


def _launch_interface_row(profile: dict[str, Any], missing_by_section: dict[str, list[dict[str, str]]]) -> MatrixRow:
    percent = _section_percent("launch_interface", missing_by_section)
    issues: list[str] = []
    if get_float(profile, "launch_interface", "elevation_max_deg") <= get_float(profile, "launch_interface", "elevation_min_deg"):
        issues.append("Elevation maximum must be greater than elevation minimum.")
    return MatrixRow(
        subsystem="Launch Interface",
        complete_percent=percent,
        status=_status(percent, issues),
        blocks=["Motion range", "Mechanical stops", "State verification", "Simulation envelope"],
        next_input=_next_missing("launch_interface", missing_by_section),
        why_it_matters="The interface defines how many launcher positions exist, what motion range is allowed, and what physical limits must be respected.",
        required_inputs=_fields("launch_interface"),
        tests=["Elevation range check", "Mechanical stop check", "Interface count check"],
        issues=issues,
    )


def _actuation_row(profile: dict[str, Any], analysis: LauncherAnalysis, missing_by_section: dict[str, list[dict[str, str]]]) -> MatrixRow:
    percent = _section_percent("actuation", missing_by_section)
    issues = list(analysis.geometry.issues)
    return MatrixRow(
        subsystem="Actuation",
        complete_percent=percent,
        status=_status(percent, issues),
        blocks=["Deploy motion", "Return motion", "Fault timeout", "Elevation simulation"],
        next_input=_next_missing("actuation", missing_by_section),
        why_it_matters="Actuation converts controller commands into physical motion. Without force, stroke, timing, and hold method the simulation cannot prove movement.",
        required_inputs=_fields("actuation") + ["future: actuator base pin", "future: actuator rod pin", "future: pivot point"],
        tests=["Approximate moment check", "Stroke per degree check", "Motion timing check", "Hold method check"],
        issues=issues,
    )


def _power_row(profile: dict[str, Any], analysis: LauncherAnalysis, missing_by_section: dict[str, list[dict[str, str]]]) -> MatrixRow:
    percent = _section_percent("power", missing_by_section)
    issues = list(analysis.power.issues)
    return MatrixRow(
        subsystem="Power Budget",
        complete_percent=percent,
        status=_status(percent, issues),
        blocks=["Controller startup", "Actuator motion", "Runtime estimate", "Brownout fault simulation"],
        next_input=_next_missing("power", missing_by_section),
        why_it_matters="Power data determines whether the selected electrical system can support peak motion and sustained controller operation.",
        required_inputs=_fields("power"),
        tests=["Peak power check", "Average power check", "Runtime energy check", "Backup power check"],
        issues=issues,
    )


def _controller_io_row(profile: dict[str, Any], analysis: LauncherAnalysis, missing_by_section: dict[str, list[dict[str, str]]]) -> MatrixRow:
    percent = _section_percent("controller", missing_by_section)
    issues = list(analysis.io.issues)
    return MatrixRow(
        subsystem="Controller I/O",
        complete_percent=percent,
        status=_status(percent, issues),
        blocks=["Sensor mapping", "Interlock logic", "Motion outputs", "Fault handling"],
        next_input=_next_missing("controller", missing_by_section),
        why_it_matters="Controller I/O defines whether the selected controller has enough channels to command motion and verify state.",
        required_inputs=_fields("controller") + ["future: named signal map", "future: normal state per input", "future: output current rating"],
        tests=["Digital input capacity", "Digital output capacity", "Analog input capacity", "Bus definition check"],
        issues=issues,
    )


def _sensors_row(profile: dict[str, Any], analysis: LauncherAnalysis, missing_by_section: dict[str, list[dict[str, str]]]) -> MatrixRow:
    percent = _section_percent("sensors", missing_by_section)
    issues = list(analysis.sensors.issues)
    return MatrixRow(
        subsystem="Sensors and Verification",
        complete_percent=percent,
        status=_status(percent, issues),
        blocks=["State machine", "Fault detection", "Position verification", "Simulation unlock"],
        next_input=_next_missing("sensors", missing_by_section),
        why_it_matters="Sensors prove the launcher is actually in the state the controller thinks it is in.",
        required_inputs=_fields("sensors") + ["future: sensor scale", "future: sensor tolerance", "future: signal fail state"],
        tests=["Stowed verification", "Deployed verification", "Feedback availability", "Fault feedback availability"],
        issues=issues,
    )


def _safety_row(profile: dict[str, Any], missing_by_section: dict[str, list[dict[str, str]]]) -> MatrixRow:
    percent = _section_percent("safety_interlocks", missing_by_section)
    issues: list[str] = []
    for field in ["emergency_stop_present", "safe_arm_state_defined", "inhibit_inputs_defined", "operator_confirm_required", "maintenance_lockout_defined"]:
        if not get_bool(profile, "safety_interlocks", field):
            issues.append(f"Safety item not confirmed: {field}")
    return MatrixRow(
        subsystem="Safety Interlocks",
        complete_percent=percent,
        status=_status(percent, issues),
        blocks=["Motion permission", "State machine", "Fault response", "Operator workflow"],
        next_input=_next_missing("safety_interlocks", missing_by_section),
        why_it_matters="Safety interlocks decide when motion must be blocked, stopped, reset, or locked out.",
        required_inputs=_fields("safety_interlocks") + ["future: reset logic", "future: interlock priority"],
        tests=["E stop blocks motion", "Maintenance lockout blocks motion", "Inhibit blocks motion", "Operator confirm required"],
        issues=issues,
    )


def _state_machine_row(profile: dict[str, Any], analysis: LauncherAnalysis, missing_by_section: dict[str, list[dict[str, str]]]) -> MatrixRow:
    dependencies = ["launcher_frame", "launch_interface", "actuation", "controller", "sensors", "safety_interlocks"]
    missing_sections = [section for section in dependencies if missing_by_section.get(section)]
    percent = round(((len(dependencies) - len(missing_sections)) / len(dependencies)) * 100, 1)
    issues = []
    if missing_sections:
        issues.append("State machine is blocked by incomplete sections: " + ", ".join(missing_sections))
    issues.extend(analysis.io.issues[:2])
    issues.extend(analysis.sensors.issues[:2])
    return MatrixRow(
        subsystem="Launcher State Machine",
        complete_percent=percent,
        status=_status(percent, issues),
        blocks=["Simulation run", "Fault tests", "Replay output", "Operator workflow"],
        next_input="Complete frame, interface, actuation, controller, sensors, and safety sections." if missing_sections else "Review state transitions and operator commands.",
        why_it_matters="The state machine is the real simulated system. It proves which data is required before motion is allowed.",
        required_inputs=["power on", "controller ready", "sensor check", "interlock check", "stowed verified", "deploy command", "elevating", "deployed verified", "hold", "fault", "reset"],
        tests=["Nominal deploy sequence", "Return to stowed sequence", "Blocked motion sequence", "Fault to reset sequence"],
        issues=issues,
    )


def _faults_row(profile: dict[str, Any], analysis: LauncherAnalysis, missing_by_section: dict[str, list[dict[str, str]]]) -> MatrixRow:
    percent = _section_percent("simulation_inputs", missing_by_section)
    ready_cases = sum(1 for case in analysis.faults.cases if case.ready)
    total_cases = len(analysis.faults.cases)
    case_percent = 100.0 if total_cases == 0 else round((ready_cases / total_cases) * 100, 1)
    combined_percent = round((percent + case_percent) / 2.0, 1)
    issues = list(analysis.faults.issues)
    if total_cases and ready_cases < total_cases:
        issues.append(f"{total_cases - ready_cases} fault cases are not ready because required data is missing.")
    return MatrixRow(
        subsystem="Fault Tests",
        complete_percent=combined_percent,
        status=_status(combined_percent, issues),
        blocks=["Fault simulation", "Recovery testing", "Report confidence"],
        next_input="Complete fault feedback, timing, and sensor noise inputs.",
        why_it_matters="Fault tests prove the controller can detect bad states instead of only showing a nominal animation.",
        required_inputs=["fault feedback", "timing limits", "sensor noise", "command latency", "response delay"],
        tests=[case.name for case in analysis.faults.cases],
        issues=issues,
    )


def _simulation_inputs_row(profile: dict[str, Any], missing_by_section: dict[str, list[dict[str, str]]]) -> MatrixRow:
    percent = _section_percent("simulation_inputs", missing_by_section)
    issues: list[str] = []
    if get_float(profile, "simulation_inputs", "time_step_sec") <= 0:
        issues.append("Time step must be greater than zero.")
    if get_float(profile, "simulation_inputs", "command_latency_ms") < 0:
        issues.append("Command latency cannot be negative.")
    return MatrixRow(
        subsystem="Simulation Inputs",
        complete_percent=percent,
        status=_status(percent, issues),
        blocks=["Replay timing", "Fault timing", "Noise behavior"],
        next_input=_next_missing("simulation_inputs", missing_by_section),
        why_it_matters="Simulation inputs define timing, delays, noise, and fault behavior so results have known assumptions.",
        required_inputs=_fields("simulation_inputs"),
        tests=["Time step check", "Latency check", "Noise check", "Fault injection setting check"],
        issues=issues,
    )


def _sensor_display_events_row() -> MatrixRow:
    status_data = get_sensor_event_status()
    loaded = bool(status_data["loaded"])
    measurement_count = int(status_data["measurement_count"])
    track_count = int(status_data["track_count"])
    issues: list[str] = []
    percent = 35.0
    status = "Needs Review"
    next_input = "Drop neutral sensor display JSON files into sample_data/sensor_events."

    if loaded:
        percent = 70.0
        next_input = "Review loaded display events and decide how they should appear in the visualization layer."
        issues.append("Sensor display events are loaded but not yet drawn in the visualization canvas.")
    else:
        issues.append(str(status_data["message"]))

    return MatrixRow(
        subsystem="Sensor Display Events",
        complete_percent=percent,
        status=status,
        blocks=["Display timeline", "Scenario visualization", "Report traceability"],
        next_input=next_input,
        why_it_matters="Neutral sensor display events provide measurement and track records for visualization without changing hardware or control behavior.",
        required_inputs=["JSON event file", "measurement records", "track display records", "display note"],
        tests=[
            "Sensor event folder scan",
            "JSON schema load",
            f"Measurement records loaded: {measurement_count}",
            f"Track display records loaded: {track_count}",
        ],
        issues=issues,
    )


def _visual_asset_library_row() -> MatrixRow:
    savage_status = get_savage_catalog_status()
    issues: list[str] = []
    percent = 25.0
    status = "Needs Review"
    next_input = "Download Savage X3D files from the Missile Launch Index and place them into sample_data/savage."
    tests = ["Savage folder scan", "X3D metadata extraction", "Catalog row generation"]

    if bool(savage_status["loaded"]):
        percent = 55.0
        next_input = "Add GUI selection for the loaded Savage visual assets."
        issues.append("Savage assets are detected but not yet selectable in the GUI.")
        tests.append(f"Loaded Savage visual assets: {savage_status['asset_count']}")
        if "first_asset" in savage_status:
            tests.append(f"First asset: {savage_status['first_asset']}")
    else:
        issues.append(str(savage_status["message"]))
        tests.append(str(savage_status["index_url"]))

    return MatrixRow(
        subsystem="Visual Asset Library",
        complete_percent=percent,
        status=status,
        blocks=["Visual reference selection", "Launcher profile asset mapping", "Report visual source traceability"],
        next_input=next_input,
        why_it_matters="Savage X3D assets can give users a visual reference, but they do not provide validated launcher engineering data.",
        required_inputs=["local .x3d files", "asset source", "selected visual reference", "profile mapping decision"],
        tests=tests,
        issues=issues,
    )


def _external_stack_row() -> MatrixRow:
    propnav_status = get_propnav_status()
    issues = ["Stone Soup, RocketPy, JSBSim, and Open DIS adapters are documented but not implemented."]
    percent = 35.0
    status = "Needs Review"
    next_input = "Drop a propNav TXYZ.OUT file into sample_data/propnav, then choose the next adapter to implement."
    tests = ["propNav trajectory file detection", "TXYZ parse test", "Replay compatibility test"]

    if propnav_status.loaded:
        percent = 45.0
        next_input = "Wire the loaded propNav trajectory into the visual replay layer."
        tests.append(f"Loaded propNav points: {propnav_status.point_count}")
        issues.append("propNav trajectory is detected but not yet drawn in the replay canvas.")
    else:
        issues.append(propnav_status.message)

    return MatrixRow(
        subsystem="External Simulation Stack",
        complete_percent=percent,
        status=status,
        blocks=["High quality tracking", "High quality dynamics", "Distributed simulation", "Trajectory replay"],
        next_input=next_input,
        why_it_matters="Optional external stacks make the simulation more rigorous. propNav can provide external trajectory replay data while the launcher profile remains user supplied.",
        required_inputs=["propNav TXYZ file", "adapter selection", "license review", "data exchange contract"],
        tests=tests,
        issues=issues,
    )


def _reporting_row(analysis: LauncherAnalysis) -> MatrixRow:
    issues: list[str] = []
    if not analysis.readiness["ready"]:
        issues.append("Report will show missing fields until profile is complete.")
    return MatrixRow(
        subsystem="Readiness Report",
        complete_percent=100.0,
        status=_status(100.0, issues),
        blocks=[],
        next_input="Export the report after each profile revision.",
        why_it_matters="The report is the useful output. It explains what is missing, what is blocked, and what tests remain.",
        required_inputs=["current profile", "current analysis"],
        tests=["Markdown export", "Blocking issue list", "Recommendation list", "Calculated summary"],
        issues=issues,
    )
