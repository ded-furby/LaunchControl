from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Iterable

from .models import ReplayEvent, VehicleState


def write_replay(path: str | Path, events: Iterable[ReplayEvent], vehicle_states: Iterable[VehicleState]) -> None:
    replay_path = Path(path)
    replay_path.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "events": [asdict(event) for event in events],
        "vehicle_states": [asdict(state) for state in vehicle_states],
    }

    with replay_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
        handle.write("\n")
