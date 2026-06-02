from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class LauncherStateMachine:
    state: str = "disabled"
    events: list[dict[str, str]] = field(default_factory=list)

    def apply(self, event: str, detail: str = "") -> str:
        previous = self.state

        transitions = {
            "disabled": {"power_on": "power_on"},
            "power_on": {"controller_ready": "controller_ready", "maintenance_lockout": "maintenance_lockout"},
            "controller_ready": {"sensor_check_passed": "sensor_check"},
            "sensor_check": {"interlock_check_passed": "interlock_check"},
            "interlock_check": {"stowed_verified": "stowed_verified", "fault": "faulted"},
            "stowed_verified": {"deploy_command": "deploy_commanded", "fault": "faulted"},
            "deploy_commanded": {"motion_started": "elevating", "fault": "faulted"},
            "elevating": {"deployed_verified": "deployed_verified", "fault": "faulted"},
            "deployed_verified": {"hold_position": "hold_position", "return_command": "return_commanded", "fault": "faulted"},
            "hold_position": {"return_command": "return_commanded", "fault": "faulted"},
            "return_commanded": {"stowed_verified": "stowed_complete", "fault": "faulted"},
            "stowed_complete": {"reset": "disabled"},
            "faulted": {"reset": "disabled"},
            "maintenance_lockout": {"reset": "disabled"},
        }

        next_state = transitions.get(self.state, {}).get(event)
        if next_state is None:
            self.events.append({"event": event, "from": previous, "to": previous, "detail": "ignored: " + detail})
            return self.state

        self.state = next_state
        self.events.append({"event": event, "from": previous, "to": self.state, "detail": detail})
        return self.state

    def run_nominal_sequence(self) -> list[dict[str, str]]:
        for event in [
            "power_on",
            "controller_ready",
            "sensor_check_passed",
            "interlock_check_passed",
            "stowed_verified",
            "deploy_command",
            "motion_started",
            "deployed_verified",
            "hold_position",
        ]:
            self.apply(event, "nominal simulated launcher sequence")
        return self.events

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_nominal_state_sequence() -> dict[str, Any]:
    machine = LauncherStateMachine()
    machine.run_nominal_sequence()
    return machine.to_dict()
