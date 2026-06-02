# LaunchControl

LaunchControl is an educational research repository for studying how open source simulation projects can be composed into a safe launch control and fire control style architecture.

This repository does not attempt to recreate operational military fire control systems such as C2BMC, THAAD TFCC, Aegis Weapon System, or GMD Fire Control. The goal is to document public, educational, and simulation oriented building blocks that resemble the major layers of those systems at a high level.

## What is implemented now

The repository now includes one runnable Python program that combines the safe educational stack into a single toy simulator:

```text
synthetic sensor -> tracker -> quality gate -> engagement manager -> launch sequence -> toy vehicle sim -> replay
```

The simulator uses fictional coordinates, synthetic measurements, toy timing, and a safe launch sequence state machine.

## Run

```bash
python -m launchcontrol --scenario scenarios/simple-training-range.json --replay replay/last-run.json
```

## Test

```bash
python -m pytest
```

## Purpose

The practical research question is:

Can public open source simulation projects be combined into a clean educational stack that demonstrates the flow from sensor data, to tracking, to engagement logic, to launch sequencing, to interceptor or vehicle simulation?

## Safe scope

This repository is intended for:

1. Synthetic simulation.
2. Public research notes.
3. Educational architecture studies.
4. Software pattern comparison.
5. Non operational visualization.
6. Test harnesses using fictional scenarios and toy parameters.

This repository is not intended for:

1. Real weapon control.
2. Live targeting.
3. Live radar or RF operation.
4. Classified or restricted data.
5. Circumventing export control or safety review.

## Recommended architecture

```mermaid
flowchart LR
    A[Sensor simulation] --> B[Track filtering and fusion]
    B --> C[Engagement management]
    C --> D[Launch control simulation]
    D --> E[Vehicle or interceptor dynamics]
    B --> F[Distributed simulation messages]
    E --> G[Visualization and replay]
    F --> G
```

## Strong open source building blocks

| Layer | Strong public examples | Use in this repo |
|---|---|---|
| Radar and sensor simulation | RadarSimPy | Synthetic radar measurements and detection logic |
| Tracking and fusion | Stone Soup | Kalman filters, track association, sensor fusion, track management |
| Vehicle dynamics | RocketPy, JSBSim | Launch trajectory, flight dynamics, vehicle state simulation |
| Guidance concepts | propNav | Simplified proportional navigation study |
| Engagement management | Skynet IADS, THAAD Simulation | Educational command and engagement logic patterns |
| Distributed simulation | Open DIS, DCS gRPC | Message exchange, replay, system integration |
| Simulation host | OpenEaagles, DCS based tooling | Visualization and scenario orchestration concepts |

## Documents

Start here:

[docs/open-source-fire-control-stack.md](docs/open-source-fire-control-stack.md)

Program architecture:

[docs/architecture.md](docs/architecture.md)

## Important note

The word LaunchControl here means educational launch sequence simulation and command architecture study. It does not mean operational launch authorization, targeting, or weapon employment software.
