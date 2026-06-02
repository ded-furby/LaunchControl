from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Literal

ThreatClass = Literal["unknown", "benign", "watch", "simulated_threat"]
LauncherCueAction = Literal["ignore", "observe", "hold_ready", "request_operator_review"]


@dataclass(frozen=True)
class SimulatedDetection:
    detection_id: str
    time_sec: float
    source: str
    range_bin: int
    doppler_bin: int
    azimuth_bin: int
    elevation_bin: int
    signal_quality: float
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class SimulatedTrack:
    track_id: str
    time_sec: float
    source: str
    local_x: float
    local_y: float
    local_z: float
    velocity_x: float
    velocity_y: float
    velocity_z: float
    confidence: float
    classification: ThreatClass
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class LauncherCueMessage:
    message_id: str
    time_sec: float
    track_id: str
    cue_action: LauncherCueAction
    confidence: float
    classification: ThreatClass
    allowed_launcher_effect: str
    blocked_launcher_effects: list[str]
    operator_message: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_launcher_cue(track: SimulatedTrack) -> LauncherCueMessage:
    if track.classification == "simulated_threat" and track.confidence >= 0.85:
        cue_action: LauncherCueAction = "request_operator_review"
        operator_message = "Simulated sensor track requires operator review. Launcher may update readiness display only."
    elif track.classification in {"watch", "simulated_threat"} and track.confidence >= 0.60:
        cue_action = "hold_ready"
        operator_message = "Simulated sensor track is elevated. Launcher may show hold ready state only."
    elif track.classification == "benign":
        cue_action = "ignore"
        operator_message = "Track classified benign by simulation rules. No launcher readiness change requested."
    else:
        cue_action = "observe"
        operator_message = "Track remains unknown. Continue observation in simulated sensor layer."

    return LauncherCueMessage(
        message_id=f"cue-{track.track_id}-{int(track.time_sec * 1000)}",
        time_sec=track.time_sec,
        track_id=track.track_id,
        cue_action=cue_action,
        confidence=track.confidence,
        classification=track.classification,
        allowed_launcher_effect="readiness display and system matrix status only",
        blocked_launcher_effects=[
            "no real launch authorization",
            "no real fire command",
            "no real targeting solution",
            "no hardware control output",
            "no autonomous engagement decision",
        ],
        operator_message=operator_message,
    )
