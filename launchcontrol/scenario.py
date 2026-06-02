from __future__ import annotations

import json
from pathlib import Path

from .models import Scenario


def load_scenario(path: str | Path) -> Scenario:
    scenario_path = Path(path)
    with scenario_path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    return Scenario(
        name=str(data["name"]),
        steps=int(data["steps"]),
        dt=float(data["dt"]),
        sensor_noise=float(data["sensor_noise"]),
        missed_detection_period=int(data["missed_detection_period"]),
        track_confirm_after=int(data["track_confirm_after"]),
        quality_threshold=float(data["quality_threshold"]),
        countdown_steps=int(data["countdown_steps"]),
        seed=int(data["seed"]),
    )
