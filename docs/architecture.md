# LaunchControl Program Architecture

LaunchControl is now a local visual simulator with a GUI window, a live scene canvas, a controller flow diagram, a data point table, and editable controller JSON.

```text
synthetic sensor -> tracker -> quality gate -> decision gate -> state machine -> toy vehicle sim -> visual replay
```

## Program layers

| Package file | Layer | What it does |
|---|---|---|
| `launchcontrol_app.py` | Top level app | Starts the GUI, matching the simple script style used by PDF Diff Viewer |
| `gui_app.py` | GUI | Tkinter window, scene canvas, controller diagram, data table, event log, JSON editor |
| `controller_specs.py` | Controller definitions | Loads controller JSON, saves controller copies, evaluates node readiness |
| `visual_simulation.py` | Step engine | Advances the simulator one frame at a time for the GUI |
| `sensor_sim.py` | Sensor simulator | Generates fictional truth states and noisy synthetic measurements |
| `tracking.py` | Track filter | Runs a small alpha beta tracker against synthetic measurements |
| `engagement.py` | Decision gate | Applies toy quality gates to decide whether the training track is accepted |
| `launch_sequence.py` | State machine | Runs a safe state sequence from safe to replay complete |
| `vehicle_sim.py` | Vehicle simulator | Generates a fictional vehicle path after the state sequence activates |
| `replay.py` | Replay output | Writes the event log and vehicle states to JSON |
| `simulation.py` | Batch orchestrator | Connects every layer into one non GUI run |

## Run

```bash
uv sync
uv run launchcontrol_app.py
```

Or run directly:

```bash
python launchcontrol_app.py
```

## Controller JSON

Controllers are stored in the `controllers` folder. A controller defines:

1. A name.
2. A description.
3. Visible data points.
4. Visual nodes.
5. Readiness conditions.
6. Threshold checks.

The GUI can load controller JSON, save a controller copy, and edit JSON inside the app.

## Boundary

This is a fictional training simulator. It uses toy coordinates, toy timing, synthetic measurements, and a simple state machine. It does not connect to real sensors, real equipment, real targeting data, or real control systems.
