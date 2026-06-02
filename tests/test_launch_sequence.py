from launchcontrol.launch_sequence import LaunchSequence


def test_launch_sequence_reaches_replay_complete() -> None:
    sequence = LaunchSequence(countdown_steps=2)

    sequence.apply(0.0, "track_observed", "test")
    sequence.apply(1.0, "track_confirmed", "test")
    sequence.apply(2.0, "authorize_simulated_launch", "test")
    sequence.apply(3.0, "start_countdown", "test")
    sequence.apply(4.0, "tick", "test")
    sequence.apply(5.0, "tick", "test")
    sequence.apply(6.0, "complete_replay", "test")

    assert sequence.state == "replay_complete"
    assert len(sequence.events) == 7
