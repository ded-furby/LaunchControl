from __future__ import annotations

from .models import EngagementDecision, Scenario, TrackEstimate


def evaluate_track(scenario: Scenario, track: TrackEstimate) -> EngagementDecision:
    if track.age < scenario.track_confirm_after:
        return EngagementDecision(
            t=track.t,
            authorized=False,
            reason="track age below confirmation threshold",
            quality=track.quality,
        )

    if track.quality < scenario.quality_threshold:
        return EngagementDecision(
            t=track.t,
            authorized=False,
            reason="track quality below threshold",
            quality=track.quality,
        )

    return EngagementDecision(
        t=track.t,
        authorized=True,
        reason="synthetic training track accepted",
        quality=track.quality,
    )
