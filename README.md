# LaunchControl

LaunchControl is a local visual simulator and builder for launcher focused control concepts.

The app is centered around the launcher portion of the system. Users enter the hardware data they plan to use, the program shows what is missing, and simulation remains locked until the required launcher data is complete.

## What is implemented now

The top level app opens a GUI window with two main areas:

1. Launcher Data
2. Visual Simulation

The Launcher Data tab lets users build a hardware profile for:

1. Launcher frame
2. Launch interface
3. Actuation
4. Power
5. Controller I/O
6. Sensors
7. Safety interlocks
8. Simulation inputs

The app checks the profile and shows exactly what still needs to be figured out. The visual simulation does not run until all required fields are complete.

## Install and Run

This repo is set up like `PDF-Diff-Viewer`: install through the Python project file and run one top level script.

```bash
uv sync
uv run launchcontrol_app.py
```

If you do not want to use uv, run it directly with Python:

```bash
python launchcontrol_app.py
```

## Hardware profiles

Hardware profiles are JSON files stored in:

```text
hardware_profiles/
```

The included example is intentionally incomplete so users can see how the readiness checker works:

```text
hardware_profiles/example_incomplete_launcher.json
```

## Simulation lockout behavior

The simulator guides the user toward a complete launcher model. If required data is missing, the Visual Simulation tab displays a locked state and the Run and Step buttons remain disabled.

The goal is not to guess the user's hardware. The goal is to show the missing engineering inputs and force the user to define them before simulating a running system.

## Test

```bash
python -m pytest
```

## Safe scope

This repository is intended for:

1. Local simulated launcher architecture studies.
2. Hardware profile completeness checks.
3. Educational GUI visualization.
4. User defined controller data points.
5. Fictional scenario playback.
6. Non operational system modeling.

This repository is not intended for:

1. Real equipment control.
2. Live targeting.
3. Live radar or RF operation.
4. Classified or restricted data.
5. Circumventing export control or safety review.

## Current architecture

```mermaid
flowchart LR
    A[User hardware profile] --> B[Readiness checker]
    B --> C{All required data present?}
    C -->|No| D[Show missing launcher data]
    C -->|Yes| E[Unlock visual simulation]
    E --> F[Controller state sequence]
    F --> G[Launcher focused visual playback]
```

## Documents

Program architecture:

[docs/architecture.md](docs/architecture.md)

Original research stack:

[docs/open-source-fire-control-stack.md](docs/open-source-fire-control-stack.md)

## Important note

LaunchControl here means a local launcher hardware builder and simulated control visualization. It does not mean operational control software.
