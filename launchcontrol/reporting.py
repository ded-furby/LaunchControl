from __future__ import annotations

from pathlib import Path
from typing import Any

from .launcher_analysis import LauncherAnalysis


def write_markdown_report(path: str | Path, profile: dict[str, Any], analysis: LauncherAnalysis) -> None:
    report_path = Path(path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    data = analysis.to_dict()

    lines: list[str] = []
    lines.append("# LaunchControl Launcher Readiness Report")
    lines.append("")
    lines.append(f"Profile: {profile.get('name', 'Unnamed profile')}")
    lines.append("")
    lines.append(f"Simulation ready: {'yes' if data['simulation_ready'] else 'no'}")
    lines.append(f"Readiness: {data['readiness']['score']}% complete")
    lines.append("")

    lines.append("## Blocking issues")
    lines.append("")
    if data["blocking_issues"]:
        for issue in data["blocking_issues"]:
            lines.append(f"1. {issue}")
    else:
        lines.append("No blocking issues were found.")
    lines.append("")

    lines.append("## Missing required fields")
    lines.append("")
    missing = data["readiness"].get("missing", [])
    if missing:
        for item in missing:
            lines.append(f"1. {item['section']} / {item['field']}: {item['hint']}")
    else:
        lines.append("No required fields are missing.")
    lines.append("")

    lines.append("## I/O analysis")
    lines.append("")
    io = data["io"]
    lines.append(f"Required digital inputs: {io['required_digital_inputs']}")
    lines.append(f"Available digital inputs: {io['available_digital_inputs']}")
    lines.append(f"Required digital outputs: {io['required_digital_outputs']}")
    lines.append(f"Available digital outputs: {io['available_digital_outputs']}")
    lines.append(f"Required analog inputs: {io['required_analog_inputs']}")
    lines.append(f"Available analog inputs: {io['available_analog_inputs']}")
    lines.append("")

    lines.append("## Power budget")
    lines.append("")
    power = data["power"]
    lines.append(f"Primary voltage VDC: {power['primary_voltage_vdc']}")
    lines.append(f"Peak power W: {power['peak_power_w']}")
    lines.append(f"Average power W: {power['average_power_w']}")
    lines.append(f"Estimated energy Wh: {power['estimated_energy_wh']}")
    lines.append("")

    lines.append("## Launcher geometry")
    lines.append("")
    geometry = data["geometry"]
    lines.append(f"Required angle travel deg: {geometry['required_angle_travel_deg']}")
    lines.append(f"Approximate required moment in lb: {geometry['approximate_required_moment_in_lb']}")
    lines.append(f"Approximate available moment in lb: {geometry['approximate_available_moment_in_lb']}")
    lines.append(f"Approximate stroke per degree in: {geometry['approximate_stroke_per_degree_in']}")
    lines.append("")

    lines.append("## Fault cases")
    lines.append("")
    for case in data["faults"]["cases"]:
        ready_text = "ready" if case["ready"] else "not ready"
        lines.append(f"1. {case['name']} - {ready_text}. {case['expected_detection']}")
    lines.append("")

    lines.append("## Recommendations")
    lines.append("")
    if data["recommendations"]:
        for recommendation in data["recommendations"]:
            lines.append(f"1. {recommendation}")
    else:
        lines.append("No recommendations were generated.")
    lines.append("")

    with report_path.open("w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))
        handle.write("\n")
