# LaunchControl Program Architecture

This program combines the documented educational stack into one runnable toy simulator.

```text
synthetic sensor -> tracker -> quality gate -> engagement manager -> launch sequence -> toy vehicle sim -> replay
```

## Program layers

| Package file | Layer | What it does |
|---|---|---|
| `sensor_sim.py` | Sensor simulator | Generates fictional truth states and noisy synthetic measurements |
| `tracking.py` | Track filter | Runs a small alpha beta tracker against synthetic measurements |
| `engagement.py` | Engagement manager | Applies toy quality gates to decide whether the training track is accepted |
| `launch_sequence.py` | Launch sequence | Runs a safe state machine from safe to replay complete |
| `vehicle_sim.py` | Vehicle simulator | Generates a fictional vehicle path after simulated launch |
| `replay.py` | Replay output | Writes the event log and vehicle states to JSON |
| `simulation.py` | Orchestrator | Connects every layer into one run |

## Run

```bash
python -m launchcontrol --scenario scenarios/simple-training-range.json --replay replay/last-run.json
```

## Test

```bash
python -m pytest
```

## Boundary

This is a fictional training simulator. It uses toy coordinates, toy timing, synthetic measurements, and a simple state machine. It does not connect to real sensors, real launch hardware, real targeting data, or real fire control systems.
