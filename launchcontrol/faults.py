from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

from .profile_values import get_bool, get_float


@dataclass(frozen=True)
class FaultCase:
    name: str
    trigger: str
    expected_detection: str
    required_data: list[str]
    ready: bool

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class FaultAnalysis:
    enabled: bool
    cases: list[FaultCase]
    issues: list[str]
    recommendations: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "enabled": self.enabled,
            "cases": [case.to_dict() for case in self.cases],
            "issues": self.issues,
            "recommendations": self.recommendations,
        }


def analyze_faults(profile: dict[str, Any]) -> FaultAnalysis:
    enabled = get_bool(profile, "simulation_inputs", "fault_injection_enabled")
    has_fault_feedback = get_bool(profile, "sensors", "fault_feedback_present")
    has_stowed = get_bool(profile, "sensors", "stowed_switch_present")
    has_deployed = get_bool(profile, "sensors", "deployed_switch_present")
    has_estop = get_bool(profile, "safety_interlocks", "emergency_stop_present")
    latency_ms = get_float(profile, "simulation_inputs", "command_latency_ms")
    response_delay_ms = get_float(profile, "simulation_inputs", "actuator_response_delay_ms")
    noise_percent = get_float(profile, "simulation_inputs", "sensor_noise_percent")

    cases = [
        FaultCase(
            name="Actuator fails to move",
            trigger="deploy command accepted but no position change occurs",
            expected_detection="deployed switch does not change and fault feedback may activate",
            required_data=["deployed_switch_present", "fault_feedback_present", "actuator_response_delay_ms"],
            ready=has_deployed and has_fault_feedback and response_delay_ms > 0.0,
        ),
        FaultCase(
            name="Actuator moves slowly",
            trigger="motion time exceeds expected response window",
            expected_detection="position feedback or deployed switch arrives late",
            required_data=["extension_time_sec", "actuator_response_delay_ms"],
            ready=response_delay_ms > 0.0,
        ),
        FaultCase(
            name="Stowed switch stuck on",
            trigger="stowed remains true after motion starts",
            expected_detection="stowed and deployed states conflict",
            required_data=["stowed_switch_present", "deployed_switch_present"],
            ready=has_stowed and has_deployed,
        ),
        FaultCase(
            name="Emergency stop opened",
            trigger="emergency stop changes state during motion",
            expected_detection="controller halts motion and enters faulted state",
            required_data=["emergency_stop_present"],
            ready=has_estop,
        ),
        FaultCase(
            name="Communication delay",
            trigger="command delay exceeds configured latency",
            expected_detection="command state lags behind expected timing",
            required_data=["command_latency_ms"],
            ready=latency_ms > 0.0,
        ),
        FaultCase(
            name="Noisy feedback",
            trigger="sensor reading varies by configured noise percent",
            expected_detection="controller rejects unstable or out of tolerance feedback",
            required_data=["sensor_noise_percent"],
            ready=noise_percent > 0.0,
        ),
    ]

    issues: list[str] = []
    recommendations: list[str] = []
    if enabled:
        for case in cases:
            if not case.ready:
                issues.append(f"Fault case not ready: {case.name}")
    else:
        recommendations.append("Enable fault injection after nominal launcher simulation is complete.")

    if has_fault_feedback:
        recommendations.append("Fault feedback is present. Map it into the controller I/O table before advanced simulation.")
    else:
        recommendations.append("Add fault feedback to support actuator, drive, or controller fault cases.")

    return FaultAnalysis(enabled=enabled, cases=cases, issues=issues, recommendations=recommendations)
