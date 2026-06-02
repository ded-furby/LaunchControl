# LaunchControl Program Architecture

LaunchControl is now centered around launcher hardware definition and simulated launcher control visualization.

The user enters the hardware they intend to model. The app checks what is missing. The visual simulator remains locked until every required launcher data point is filled in.

```text
launcher hardware profile -> readiness checker -> missing input guide -> simulation unlock -> visual launcher playback
```

## Program layers

| Package file | Layer | What it does |
|---|---|---|
| `launchcontrol_app.py` | Top level app | Starts the launcher builder GUI |
| `launcher_builder_gui.py` | Launcher builder GUI | Hardware profile editor, readiness checklist, missing data guide, locked visual simulation |
| `hardware_schema.py` | Launcher hardware schema | Defines required launcher sections, fields, hints, profile loading, saving, and readiness checks |
| `hardware_profiles/example_incomplete_launcher.json` | Example profile | Demonstrates missing launcher data behavior |
| `visual_simulation.py` | Step engine | Advances the visual simulator one frame at a time after profile completion |
| `sensor_sim.py` | Sensor simulator | Generates fictional synthetic observations for the visual playback |
| `tracking.py` | Track filter | Runs a small synthetic tracker for visualization |
| `engagement.py` | Decision gate | Applies toy quality gates for local simulation behavior |
| `launch_sequence.py` | State machine | Runs a safe state sequence for the simulated launcher flow |
| `vehicle_sim.py` | Vehicle simulator | Generates a fictional object path for visual replay |
| `replay.py` | Replay output | Writes the event log and vehicle states to JSON |
| `simulation.py` | Batch orchestrator | Connects every layer into one non GUI run |

## Launcher hardware sections

The current required sections are:

1. Launcher frame.
2. Launch interface.
3. Actuation.
4. Power.
5. Controller I/O.
6. Sensors.
7. Safety interlocks.
8. Simulation inputs.

## Run

```bash
uv sync
uv run launchcontrol_app.py
```

Or run directly:

```bash
python launchcontrol_app.py
```

## User workflow

1. Open the app.
2. Load or create a launcher hardware profile.
3. Fill in the required launcher hardware fields.
4. Select missing fields to see guidance on what must be figured out first.
5. Save the profile.
6. Run the visual simulation only after the profile is complete.

## Boundary

This is a fictional local simulation and launcher hardware planning tool. It uses toy coordinates, toy timing, synthetic measurements, and a simple state machine. It does not connect to real sensors, real equipment, real targeting data, or real control systems.
