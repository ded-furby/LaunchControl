from __future__ import annotations

from dataclasses import dataclass, field

from .models import ReplayEvent


@dataclass
class LaunchSequence:
    countdown_steps: int
    state: str = "safe"
    countdown_remaining: int = 0
    events: list[ReplayEvent] = field(default_factory=list)

    def apply(self, t: float, event: str, detail: str) -> None:
        previous = self.state

        if self.state == "safe" and event == "track_observed":
            self.state = "track_observed"
        elif self.state == "track_observed" and event == "track_confirmed":
            self.state = "track_confirmed"
        elif self.state == "track_confirmed" and event == "authorize_simulated_launch":
            self.state = "simulated_launch_authorized"
        elif self.state == "simulated_launch_authorized" and event == "start_countdown":
            self.state = "countdown"
            self.countdown_remaining = self.countdown_steps
        elif self.state == "countdown" and event == "abort":
            self.state = "aborted"
        elif self.state == "countdown" and event == "tick":
            self.countdown_remaining -= 1
            if self.countdown_remaining <= 0:
                self.state = "launched"
        elif self.state in {"launched", "aborted"} and event == "complete_replay":
            self.state = "replay_complete"
        else:
            self.events.append(
                ReplayEvent(
                    t=t,
                    layer="launch_sequence",
                    event="ignored",
                    detail=f"{event} ignored while state was {self.state}: {detail}",
                )
            )
            return

        self.events.append(
            ReplayEvent(
                t=t,
                layer="launch_sequence",
                event=event,
                detail=f"{previous} -> {self.state}: {detail}",
            )
        )
