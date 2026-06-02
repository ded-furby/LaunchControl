# LaunchControl

LaunchControl is an educational research repository for studying how public simulation ideas can be composed into a safe fictional training simulator.

This repository does not attempt to recreate real world control systems. The goal is to document public, educational, and simulation oriented building blocks that resemble high level software layers.

## What is implemented now

The repository now includes one runnable Python program that combines the safe educational stack into a single toy simulator:

```text
synthetic sensor -> tracker -> quality gate -> decision gate -> state machine -> toy vehicle sim -> replay
```

The simulator uses fictional coordinates, synthetic measurements, toy timing, and a safe state machine.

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

The app writes the replay file here:

```text
replay/last-run.json
```

You can still run the package entry point directly:

```bash
python -m launchcontrol --scenario scenarios/simple-training-range.json --replay replay/last-run.json
```

## Test

```bash
python -m pytest
```

## Purpose

The practical research question is:

Can public open source simulation projects be combined into a clean educational stack that demonstrates the flow from synthetic data, to tracking, to decision logic, to state sequencing, to toy vehicle simulation?

## Safe scope

This repository is intended for:

1. Synthetic simulation.
2. Public research notes.
3. Educational architecture studies.
4. Software pattern comparison.
5. Non operational visualization.
6. Test harnesses using fictional scenarios and toy parameters.

This repository is not intended for:

1. Real equipment control.
2. Live targeting.
3. Live radar or RF operation.
4. Classified or restricted data.
5. Circumventing export control or safety review.

## Recommended architecture

```mermaid
flowchart LR
    A[Sensor simulation] --> B[Track filtering and fusion]
    B --> C[Decision management]
    C --> D[State sequence simulation]
    D --> E[Toy vehicle dynamics]
    B --> F[Distributed simulation messages]
    E --> G[Visualization and replay]
    F --> G
```

## Strong open source building blocks

| Layer | Strong public examples | Use in this repo |
|---|---|---|
| Radar and sensor simulation | RadarSimPy | Synthetic measurements and detection logic |
| Tracking and fusion | Stone Soup | Kalman filters, track association, sensor fusion, track management |
| Vehicle dynamics | RocketPy, JSBSim | Trajectory, flight dynamics, vehicle state simulation |
| Guidance concepts | propNav | Simplified proportional navigation study |
| Decision management | Skynet IADS, THAAD Simulation | Educational command and scenario logic patterns |
| Distributed simulation | Open DIS, DCS gRPC | Message exchange, replay, system integration |
| Simulation host | OpenEaagles, DCS based tooling | Visualization and scenario orchestration concepts |

## Documents

Start here:

[docs/open-source-fire-control-stack.md](docs/open-source-fire-control-stack.md)

Program architecture:

[docs/architecture.md](docs/architecture.md)

## Important note

LaunchControl here means educational state sequence simulation and command architecture study. It does not mean operational control software.
